"""Firma minisign de las actualizaciones: cada archivo de la Release lleva al lado su <archivo>.minisig.

La suma SHA-256 va en la misma Release que el archivo, así que quien pudiera cambiar uno podría cambiar la
otra. La firma no: solo la puede hacer quien tiene la clave secreta, que no está en el repositorio. Aquí va la
clave pública con la que se comprueba.

Formato (https://jedisct1.github.io/minisign/), solo el de las firmas actuales («ED»: Ed25519 sobre el
BLAKE2b-512 del archivo):
    untrusted comment: <texto libre, sin firmar>
    base64(«ED» + identificador de la clave (8 bytes) + firma del BLAKE2b-512 (64 bytes))
    trusted comment: <texto firmado; lleva «file:<nombre del archivo>»>
    base64(firma de (la firma anterior + el texto firmado) (64 bytes))
"""
import base64
import binascii

CLAVE_PUBLICA = 'RWS3pqmDxj8/84+a3Qc824qv8TDNVmBIXsDcfnhWVZ2VKH7Q2IjrS3L2'
EXTENSION = '.minisig'
MAX_FIRMA = 4096                  # bytes: un .minisig ocupa unos 300

# Firma auténtica (hecha con minisign y nuestra clave) de un «ejemplo.txt» que solo contiene b'prueba de firma\n':
# para comprobar en las pruebas y en la autoprueba que la clave y la verificación funcionan.
EJEMPLO = '''untrusted comment: signature from minisign secret key
RUS3pqmDxj8/86113Qm0Ck5Fjhoz+KUlfRSnlPK8iDNbHdt8lfSln2DN0Iq8bzspjcko3cnoXmGydB6In/Cfx5sYOCP1sCSBAww=
trusted comment: timestamp:1765540000\tfile:ejemplo.txt\thashed
B2Pl4BX5ab2EfyPbIyPxhJuWlONQYjABg/yiaZG/tOEcrkPHj/pcz2QfZoSA4Z66pIo7en8hwfbO2ZEf2S2YAg==
'''

_CONFIADO = 'trusted comment: '


class FirmaNoValida(Exception):
    pass


def _base64(texto, largo):
    try:
        datos = base64.b64decode(texto.strip(), validate=True)
    except (binascii.Error, ValueError) as e:
        raise FirmaNoValida('base64 no válido') from e
    if len(datos) != largo:
        raise FirmaNoValida('tamaño inesperado')
    return datos


def comprobar(blake2b, nombre, minisig, clave=None):
    """Comprueba que `minisig` (el contenido del .minisig) firma, con nuestra clave, un archivo que se llama
    `nombre` y cuyo BLAKE2b-512 es `blake2b` (64 bytes). Si no, lanza FirmaNoValida.

    El nombre lleva la versión: así no se puede hacer pasar una versión antigua, con su firma auténtica, por
    una nueva."""
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    publica = _base64(clave or CLAVE_PUBLICA, 42)
    lineas = minisig.replace('\r\n', '\n').rstrip('\n').split('\n')
    if len(lineas) != 4 or not lineas[2].startswith(_CONFIADO):
        raise FirmaNoValida('no es una firma de minisign')
    firma, comentario = _base64(lineas[1], 74), lineas[2][len(_CONFIADO):]
    if publica[:2] != b'Ed' or firma[:2] != b'ED':
        raise FirmaNoValida('algoritmo no admitido')
    if firma[2:10] != publica[2:10]:
        raise FirmaNoValida('firmado con otra clave')
    verificador = Ed25519PublicKey.from_public_bytes(publica[10:])
    try:
        verificador.verify(firma[10:], blake2b)
        verificador.verify(_base64(lineas[3], 64), firma[10:] + comentario.encode('utf-8'))
    except InvalidSignature as e:
        raise FirmaNoValida('la firma no corresponde') from e
    if f'file:{nombre}' not in comentario.split('\t'):
        raise FirmaNoValida('la firma es de otro archivo')
