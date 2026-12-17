"""Permisos del directorio privado de SQLite y sus copias. No cambia ACL ajenas."""
import os
from pathlib import Path
import stat
import subprocess


_AVISO = ("No se pudo verificar el acceso privado a ViajesAventura. "
          "Revisa los permisos de la carpeta de datos y sus copias antes de continuar.")

# El script es constante. La ruta se pasa como dato y nunca se interpreta como código.
_WINDOWS = r"""
$ErrorActionPreference = 'Stop'
$dir = [IO.DirectoryInfo]::new($env:VA_DIRECTORIO)
$sid = [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
$permitidos = @($sid,'S-1-5-18','S-1-5-32-544')
if (-not $dir.Exists) {
    $acl = [Security.AccessControl.DirectorySecurity]::new()
    $acl.SetSecurityDescriptorSddlForm("D:P(A;OICI;FA;;;$sid)(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)")
    $dir.Create($acl)
    $dir.Refresh()
}
function Comprobar-Acceso($elemento) {
    if ($elemento.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Enlace' }
    $acl = $elemento.GetAccessControl()
    if ($acl.GetOwner([Security.Principal.SecurityIdentifier]).Value -notin $permitidos) {
        throw 'Propietario desconocido'
    }
    $reglas = $acl.GetAccessRules($true,$true,[Security.Principal.SecurityIdentifier])
    if ($reglas.Count -eq 0) { throw 'Sin reglas' }
    foreach ($regla in $reglas) {
        if ($regla.AccessControlType -eq 'Allow' -and $regla.IdentityReference.Value -notin $permitidos) {
            throw 'Acceso adicional'
        }
    }
}
Comprobar-Acceso $dir
foreach ($archivo in $dir.GetFiles('*.db*')) { Comprobar-Acceso $archivo }
"""


def asegurar_directorio(ruta):
    ruta = Path(ruta).absolute()
    if ruta.is_symlink():
        raise PermissionError(_AVISO)
    if os.name == "nt":
        powershell = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
        try:
            subprocess.run([str(powershell), "-NoProfile", "-NonInteractive", "-Command", _WINDOWS],
                           env={**os.environ, "VA_DIRECTORIO": str(ruta)},
                           creationflags=subprocess.CREATE_NO_WINDOW,
                           capture_output=True, check=True, timeout=20)
        except (OSError, subprocess.SubprocessError) as exc:
            raise PermissionError(_AVISO) from exc
    else:
        ruta.mkdir(parents=True, exist_ok=True, mode=0o700)
        for objeto in (ruta, *ruta.glob("*.db*")):
            info = objeto.lstat()
            if stat.S_ISLNK(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
                raise PermissionError(_AVISO)


def crear_archivo_privado(ruta):
    # Reserva exclusiva, incluso si otra instancia intenta crear el mismo archivo.
    fd = os.open(ruta, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    os.close(fd)
