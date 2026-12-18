## Sección 1
Los datos a consultar del json de power esta en properties y siguiendo en parameters, de acuerdo la comunidad a consultar es la de RE (energias renovables), ya que esta centrado en la radiación solar debido a que se comparara distintas ciudades en sus datos metereologicos.

Error presente en el notebook_1 de exploración debido a una red IPV6 que deja atascado el codigo probablemente mala conexión mia.

Todavia no solucione el error de la ipv6 y sigue siendo el cuello de botella, posterior a eso si logre hacer la consulta de 20 años entiendo mejor lo de panda y numpy para validación de datos y verificación de los mismos, ahora ya se guarda es en un archivo .json para no consultar dos veces la api, aunque lo hace posteriormente pero a modo de comparación de datos con los principales, siguiente paso es empezar la construcción de la carpeta datos.

## Seccion 2
Ya esta el avance modular, creación de archivos donde residira la logica y los cuadernos solo haran el trabajo de pedir y mostrar los datos, ya fue solucionado el error del IPV6 ya no se demora hasta hacer el timeout, falta por creación el cache las graficas y procesamiento de los datos

Al momento de hacer el cache para no saturar las peticiones hechas a la API se hara matizada y por secciones dividas en archivos dependiendo lo que se solicite, tendra una caducidad ya que el cache debe refrescarse en caso de fechas futuras, al momento de guardar en el cache se tendra en cuenta es los parametros + lugar  y en dado caso tmb la community.

## Seccion 3
Pendiente verficar la latencia de los datos de la api de POWER, realizados varios test para verificar contra casos no afortunados, ya no hay error de IPV6, la cache tiene los parametros para saber que debe guardar de cada petición y identificar de que ciudad proviene, ya que en cada ciudad se guardara todos los datos de comunidad y parametros para posteriores comparaciones.
