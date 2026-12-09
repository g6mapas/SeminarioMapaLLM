"""Clientes LLM para los baselines B1 y B2.

Se evita depender de SDKs: solo se usa `urllib` de la biblioteca estándar.
Hay tres implementaciones:

- `ClienteOpenAI`: cualquier endpoint compatible con `/chat/completions`.
- `ClienteGemini`: API nativa de Google Gemini (`generateContent`).
- `ClienteOllama`: endpoint local `/api/chat`.
- `ClienteGuion`: respuestas pregrabadas para pruebas y ejecuciones sin red.

`ClienteCache` envuelve a cualquiera de los anteriores y guarda las respuestas
indexadas por el hash del modelo y de los mensajes.
"""
from __future__ import annotations

import hashlib
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Protocol

MODELO_GEMINI_POR_DEFECTO = "gemini-3.1-flash-lite"
BASE_GEMINI = "https://generativelanguage.googleapis.com/v1beta"


class ErrorLLM(RuntimeError):
    """Error de comunicación o de formato con el proveedor."""


class ClienteLLM(Protocol):
    def completar(
        self,
        sistema: str,
        usuario: str,
        *,
        doc_id: str | None = None,
        temperatura: float = 0.0,
        max_tokens: int = 2048,
    ) -> str: ...


def _post_json(url: str, cuerpo: dict, cabeceras: dict[str, str], timeout: int) -> dict:
    datos = json.dumps(cuerpo, ensure_ascii=False).encode("utf-8")
    peticion = urllib.request.Request(url, data=datos, method="POST")
    peticion.add_header("Content-Type", "application/json")
    for clave, valor in cabeceras.items():
        peticion.add_header(clave, valor)
    try:
        with urllib.request.urlopen(peticion, timeout=timeout) as respuesta:
            texto = respuesta.read().decode("utf-8")
    except urllib.error.HTTPError as error:
        detalle = error.read().decode("utf-8", errors="replace")[:500]
        raise ErrorLLM(f"HTTP {error.code}: {detalle}") from error
    except urllib.error.URLError as error:
        raise ErrorLLM(f"no se pudo conectar: {error.reason}") from error
    try:
        return json.loads(texto)
    except json.JSONDecodeError as error:
        raise ErrorLLM(f"respuesta no JSON: {texto[:300]}") from error


def _reintentable(error: ErrorLLM) -> bool:
    """Solo se reintentan errores transitorios (red, 429 y 5xx)."""
    texto = str(error)
    if texto.startswith("HTTP "):
        try:
            codigo = int(texto.split()[1].rstrip(":"))
        except (IndexError, ValueError):
            return True
        return codigo == 429 or codigo >= 500
    return True


def _con_reintentos(funcion, intentos: int = 4) -> Any:
    ultimo: Exception | None = None
    for intento in range(intentos):
        try:
            return funcion()
        except ErrorLLM as error:
            ultimo = error
            if not _reintentable(error):
                break
            if intento + 1 < intentos:
                espera = 30 * (intento + 1) if str(error).startswith("HTTP 429") else 2**intento
                time.sleep(espera)
    raise ErrorLLM(str(ultimo))


def leer_api_key(api_key: str | None = None, archivo: Path | None = None) -> str | None:
    """Devuelve la clave pasada o la lee de un archivo, sin exponerla en argumentos."""
    if api_key:
        return api_key
    if archivo:
        ruta = Path(archivo).expanduser()
        if not ruta.exists():
            raise ValueError(f"no existe el archivo de clave: {ruta}")
        valor = ruta.read_text(encoding="utf-8").strip()
        if not valor:
            raise ValueError(f"el archivo de clave está vacío: {ruta}")
        return valor
    return None


class ClienteOpenAI:
    """Cliente para endpoints compatibles con OpenAI."""

    def __init__(
        self,
        modelo: str,
        *,
        base_url: str | None = None,
        api_key: str | None = None,
        timeout: int = 120,
        formato_json: bool = True,
    ) -> None:
        self.modelo = modelo
        self.base_url = (base_url or os.environ.get("OPENAI_BASE_URL") or "https://api.openai.com/v1").rstrip("/")
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self.timeout = timeout
        self.formato_json = formato_json

    def completar(
        self,
        sistema: str,
        usuario: str,
        *,
        doc_id: str | None = None,
        temperatura: float = 0.0,
        max_tokens: int = 2048,
    ) -> str:
        if not self.api_key:
            raise ErrorLLM("falta OPENAI_API_KEY")
        cuerpo: dict[str, Any] = {
            "model": self.modelo,
            "messages": [
                {"role": "system", "content": sistema},
                {"role": "user", "content": usuario},
            ],
            "temperature": temperatura,
            "max_tokens": max_tokens,
        }
        if self.formato_json:
            cuerpo["response_format"] = {"type": "json_object"}
        cabeceras = {"Authorization": f"Bearer {self.api_key}"}
        datos = _con_reintentos(
            lambda: _post_json(
                f"{self.base_url}/chat/completions", cuerpo, cabeceras, self.timeout
            )
        )
        try:
            contenido = datos["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as error:
            raise ErrorLLM(f"respuesta inesperada: {str(datos)[:300]}") from error
        if isinstance(contenido, list):
            contenido = "".join(
                parte.get("text", "")
                for parte in contenido
                if isinstance(parte, dict)
            )
        if not isinstance(contenido, str) or not contenido.strip():
            raise ErrorLLM("respuesta vacía")
        return contenido


class ClienteGemini:
    """Cliente para la API nativa de Google Gemini.

    Usa `generateContent` con `responseMimeType = application/json` para pedir
    una salida JSON. La clave se lee de `GEMINI_API_KEY` o `GOOGLE_API_KEY` si no
    se pasa explícitamente.
    """

    def __init__(
        self,
        modelo: str,
        *,
        base_url: str | None = None,
        api_key: str | None = None,
        timeout: int = 120,
        formato_json: bool = True,
    ) -> None:
        self.modelo = modelo
        self.base_url = (
            base_url
            or os.environ.get("GEMINI_BASE_URL")
            or BASE_GEMINI
        ).rstrip("/")
        self.api_key = (
            api_key
            or os.environ.get("GEMINI_API_KEY")
            or os.environ.get("GOOGLE_API_KEY")
        )
        self.timeout = timeout
        self.formato_json = formato_json

    def completar(
        self,
        sistema: str,
        usuario: str,
        *,
        doc_id: str | None = None,
        temperatura: float = 0.0,
        max_tokens: int = 2048,
    ) -> str:
        if not self.api_key:
            raise ErrorLLM("falta GEMINI_API_KEY (o GOOGLE_API_KEY)")
        configuracion: dict[str, Any] = {
            "temperature": temperatura,
            "maxOutputTokens": max_tokens,
        }
        if self.formato_json:
            configuracion["responseMimeType"] = "application/json"
        cuerpo = {
            "systemInstruction": {"parts": [{"text": sistema}]},
            "contents": [{"role": "user", "parts": [{"text": usuario}]}],
            "generationConfig": configuracion,
        }
        modelo = urllib.parse.quote(self.modelo, safe="")
        clave = urllib.parse.quote(self.api_key, safe="")
        url = f"{self.base_url}/models/{modelo}:generateContent?key={clave}"
        datos = _con_reintentos(
            lambda: _post_json(url, cuerpo, {}, self.timeout)
        )

        bloqueo = (datos.get("promptFeedback") or {}).get("blockReason")
        if bloqueo:
            raise ErrorLLM(f"respuesta bloqueada por seguridad: {bloqueo}")

        try:
            candidato = datos["candidates"][0]
            partes = candidato["content"]["parts"]
        except (KeyError, IndexError, TypeError) as error:
            raise ErrorLLM(f"respuesta inesperada: {str(datos)[:300]}") from error

        contenido = "".join(
            parte.get("text", "") for parte in partes if isinstance(parte, dict)
        )
        if not contenido.strip():
            motivo = candidato.get("finishReason") or "desconocido"
            raise ErrorLLM(f"respuesta vacía (finishReason={motivo})")
        if candidato.get("finishReason") == "MAX_TOKENS":
            raise ErrorLLM("respuesta truncada por maxOutputTokens")
        return contenido


class ClienteOllama:
    """Cliente para un servidor Ollama local."""

    def __init__(
        self,
        modelo: str,
        *,
        base_url: str | None = None,
        timeout: int = 180,
    ) -> None:
        self.modelo = modelo
        self.base_url = (
            base_url or os.environ.get("OLLAMA_HOST") or "http://localhost:11434"
        ).rstrip("/")
        self.timeout = timeout

    def completar(
        self,
        sistema: str,
        usuario: str,
        *,
        doc_id: str | None = None,
        temperatura: float = 0.0,
        max_tokens: int = 2048,
    ) -> str:
        cuerpo = {
            "model": self.modelo,
            "messages": [
                {"role": "system", "content": sistema},
                {"role": "user", "content": usuario},
            ],
            "stream": False,
            "format": "json",
            "options": {"temperature": temperatura, "num_predict": max_tokens},
        }
        datos = _con_reintentos(
            lambda: _post_json(
                f"{self.base_url}/api/chat", cuerpo, {}, self.timeout
            )
        )
        try:
            contenido = datos["message"]["content"]
        except (KeyError, TypeError) as error:
            raise ErrorLLM(f"respuesta inesperada: {str(datos)[:300]}") from error
        if not isinstance(contenido, str) or not contenido.strip():
            raise ErrorLLM("respuesta vacía")
        return contenido


class ClienteGuion:
    """Cliente sin red: devuelve respuestas pregrabadas.

    La búsqueda se hace por `doc_id`, luego por el hash del mensaje y, por
    último, por la respuesta por defecto. Es útil para probar el runner y para
    reproducir una ejecución ya realizada.
    """

    def __init__(
        self,
        respuestas: dict[str, str] | None = None,
        *,
        defecto: str = "{}",
        modelo: str = "guion",
    ) -> None:
        self.respuestas = respuestas or {}
        self.defecto = defecto
        self.modelo = modelo

    def completar(
        self,
        sistema: str,
        usuario: str,
        *,
        doc_id: str | None = None,
        temperatura: float = 0.0,
        max_tokens: int = 2048,
    ) -> str:
        if doc_id and doc_id in self.respuestas:
            return self.respuestas[doc_id]
        clave = _hash_mensajes(sistema, usuario)
        if clave in self.respuestas:
            return self.respuestas[clave]
        return self.defecto


def _hash_mensajes(sistema: str, usuario: str, modelo: str = "") -> str:
    contenido = f"{modelo}\n{sistema}\n{usuario}".encode("utf-8")
    return hashlib.sha256(contenido).hexdigest()


class ClienteCache:
    """Caché persistente de respuestas indexada por hash de los mensajes."""

    def __init__(self, cliente: ClienteLLM, ruta: Path) -> None:
        self.cliente = cliente
        self.ruta = Path(ruta)
        self._datos: dict[str, str] = {}
        if self.ruta.exists():
            try:
                cargados = json.loads(self.ruta.read_text(encoding="utf-8"))
                if isinstance(cargados, dict):
                    self._datos = {
                        str(k): str(v)
                        for k, v in cargados.items()
                        if isinstance(v, str)
                    }
            except (json.JSONDecodeError, OSError):
                self._datos = {}

    def _modelo(self) -> str:
        return str(getattr(self.cliente, "modelo", ""))

    def completar(
        self,
        sistema: str,
        usuario: str,
        *,
        doc_id: str | None = None,
        temperatura: float = 0.0,
        max_tokens: int = 2048,
    ) -> str:
        clave = _hash_mensajes(sistema, usuario, self._modelo())
        if clave in self._datos:
            return self._datos[clave]
        respuesta = self.cliente.completar(
            sistema,
            usuario,
            doc_id=doc_id,
            temperatura=temperatura,
            max_tokens=max_tokens,
        )
        self._datos[clave] = respuesta
        self.guardar()
        return respuesta

    def guardar(self) -> None:
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        temporal = self.ruta.with_suffix(self.ruta.suffix + ".tmp")
        temporal.write_text(
            json.dumps(self._datos, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        temporal.replace(self.ruta)


def cargar_guion(ruta: Path) -> dict[str, str]:
    datos = json.loads(Path(ruta).read_text(encoding="utf-8"))
    if not isinstance(datos, dict):
        raise ValueError("el guion debe ser un objeto JSON")
    return {str(k): str(v) for k, v in datos.items()}


def crear_cliente(
    proveedor: str,
    *,
    modelo: str,
    base_url: str | None = None,
    api_key: str | None = None,
    api_key_file: Path | None = None,
    guion: Path | None = None,
    defecto: str = "{}",
    cache: Path | None = None,
    formato_json: bool = True,
) -> ClienteLLM:
    proveedor = proveedor.lower()
    clave = leer_api_key(api_key, api_key_file)
    if proveedor == "openai":
        cliente: ClienteLLM = ClienteOpenAI(
            modelo,
            base_url=base_url,
            api_key=clave,
            formato_json=formato_json,
        )
    elif proveedor == "gemini":
        cliente = ClienteGemini(
            modelo,
            base_url=base_url,
            api_key=clave,
            formato_json=formato_json,
        )
    elif proveedor == "ollama":
        cliente = ClienteOllama(modelo, base_url=base_url)
    elif proveedor == "guion":
        respuestas = cargar_guion(guion) if guion else {}
        cliente = ClienteGuion(respuestas, defecto=defecto, modelo=modelo)
    else:
        raise ValueError(f"proveedor desconocido: {proveedor}")
    if cache is not None:
        cliente = ClienteCache(cliente, cache)
    return cliente
