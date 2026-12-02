from fastapi import APIRouter, Request

from app.core.limitador import MAX_FALLOS_POR_IP, MAX_FALLOS_POR_USUARIO
from app.core.reloj import Ahora
from app.deps import DbSession, Firmador, Limitador
from app.schemas.auth import LoginEntrada, LoginRespuesta
from app.services.auth import AuthService, normalizar_usuario
from app.services.errores import CredencialesInvalidas, DemasiadosIntentos

router = APIRouter(prefix="/auth", tags=["autenticación"])


def _ip_del_cliente(request: Request) -> str:
    """Detrás del proxy de Render, el cliente es la primera dirección de X-Forwarded-For."""
    primera = request.headers.get("x-forwarded-for", "").split(",")[0].strip()
    if primera:
        return primera
    return request.client.host if request.client else "desconocida"


@router.post("/login", response_model=LoginRespuesta)
def login(
    request: Request,
    db: DbSession,
    firmador: Firmador,
    limitador: Limitador,
    ahora: Ahora,
    datos: LoginEntrada,
):
    ip = _ip_del_cliente(request)
    clave_ip = f"ip:{ip}"
    clave_par = f"par:{ip}|{normalizar_usuario(datos.usuario)}"
    if limitador.bloqueado(clave_ip, MAX_FALLOS_POR_IP, ahora) or limitador.bloqueado(
        clave_par, MAX_FALLOS_POR_USUARIO, ahora
    ):
        raise DemasiadosIntentos()

    try:
        sesion = AuthService(db, firmador).iniciar_sesion(datos.usuario, datos.password, ahora)
    except CredencialesInvalidas:
        limitador.registrar_fallo(clave_ip, ahora)
        limitador.registrar_fallo(clave_par, ahora)
        raise
    limitador.limpiar(clave_par)
    return LoginRespuesta(
        token=sesion.token,
        vence=sesion.vence,
        usuario=sesion.administrador.usuario,
        restaurante=sesion.restaurante.nombre,
        slug=sesion.restaurante.slug,
    )
