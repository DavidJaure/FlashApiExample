from flask import Flask, request, render_template_string
import requests

# app.py
# GitHub Copilot

app = Flask(__name__)

# URL del endpoint de login remoto (donde se validan las credenciales)
API_URL = "https://flashapiexample-production.up.railway.app/users/login"
# URL del endpoint de registro remoto (NUEVO)
REGISTER_API_URL = "https://flashapiexample-production.up.railway.app/users/register"
# URL para mostrar un meme en caso de error (texto actualizado para ser genérico)
MEME_URL = "https://cataas.com/cat/says/OPERACION%20FALLIDA"

INDEX_HTML = """
<!doctype html>
<html lang="es">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Login de Usuario</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        /* Estilo base para la fuente Inter */
        body { font-family: 'Inter', sans-serif; }
    </style>
</head>
<body class="bg-indigo-600 flex items-center justify-center min-h-screen p-4">
    <div class="w-full max-w-sm bg-white p-10 rounded-3xl shadow-2xl border-b-4 border-indigo-400 transform transition duration-500 hover:shadow-indigo-500/50">
        <h2 class="text-4xl font-extrabold text-indigo-700 mb-8 text-center tracking-tighter">
            🚀 Acceso al Sistema
        </h2>
        <form method="post" class="space-y-6">
            <div>
                <label for="username" class="block text-sm font-semibold text-gray-700 mb-2">Usuario</label>
                <input id="username" name="username" required 
                       class="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-4 focus:ring-pink-200 focus:border-pink-500 transition duration-300 ease-in-out shadow-sm text-lg"
                       placeholder="Ingresa tu nombre de usuario" autocomplete="username">
            </div>
            <div>
                <label for="password" class="block text-sm font-semibold text-gray-700 mb-2">Contraseña</label>
                <input id="password" name="password" type="password" required 
                       class="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-4 focus:ring-pink-200 focus:border-pink-500 transition duration-300 ease-in-out shadow-sm text-lg"
                       placeholder="Ingresa tu contraseña" autocomplete="current-password">
            </div>
            <button type="submit" 
                    class="w-full flex justify-center py-3 px-4 rounded-xl shadow-lg text-lg font-bold text-white bg-pink-500 hover:bg-pink-600 focus:outline-none focus:ring-4 focus:ring-pink-300 transition duration-300 ease-in-out transform hover:scale-[1.02] active:scale-[0.99]">
                Entrar
            </button>
        </form>
        <p class="mt-8 text-center text-sm text-gray-500">
            ¿No tienes cuenta? 
            <a href="/register" class="font-bold text-pink-500 hover:text-pink-600 transition duration-150">Regístrate aquí</a>
        </p>
    </div>
</body>
</html>
"""

REGISTER_HTML = """
<!doctype html>
<html lang="es">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Registro de Usuario</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        /* Estilo base para la fuente Inter */
        body { font-family: 'Inter', sans-serif; }
    </style>
</head>
<body class="bg-indigo-600 flex items-center justify-center min-h-screen p-4">
    <div class="w-full max-w-sm bg-white p-10 rounded-3xl shadow-2xl border-b-4 border-pink-400 transform transition duration-500 hover:shadow-pink-500/50">
        <h2 class="text-4xl font-extrabold text-pink-600 mb-8 text-center tracking-tighter">
            📝 Nuevo Usuario
        </h2>
        <form method="post" class="space-y-6">
            <div>
                <label for="username" class="block text-sm font-semibold text-gray-700 mb-2">Usuario</label>
                <input id="username" name="username" required 
                       class="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-4 focus:ring-indigo-200 focus:border-indigo-500 transition duration-300 ease-in-out shadow-sm text-lg"
                       placeholder="Define un nombre de usuario" autocomplete="username">
            </div>
            <div>
                <label for="password" class="block text-sm font-semibold text-gray-700 mb-2">Contraseña</label>
                <input id="password" name="password" type="password" required 
                       class="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-4 focus:ring-indigo-200 focus:border-indigo-500 transition duration-300 ease-in-out shadow-sm text-lg"
                       placeholder="Define una contraseña segura" autocomplete="new-password">
            </div>
            <button type="submit" 
                    class="w-full flex justify-center py-3 px-4 rounded-xl shadow-lg text-lg font-bold text-white bg-indigo-500 hover:bg-indigo-600 focus:outline-none focus:ring-4 focus:ring-indigo-300 transition duration-300 ease-in-out transform hover:scale-[1.02] active:scale-[0.99]">
                Registrarse
            </button>
        </form>
        <p class="mt-8 text-center text-sm text-gray-500">
            ¿Ya tienes cuenta? 
            <a href="/" class="font-bold text-indigo-500 hover:text-indigo-600 transition duration-150">Inicia Sesión</a>
        </p>
    </div>
</body>
</html>
"""

REGISTER_SUCCESS_HTML = """
<!doctype html>
<html lang="es">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Registro Exitoso</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        body { font-family: 'Inter', sans-serif; }
    </style>
</head>
<body class="bg-indigo-600 flex items-center justify-center min-h-screen p-4">
    <div class="w-full max-w-xl bg-white p-10 rounded-3xl shadow-2xl text-center border-b-4 border-pink-400">
        <div class="mx-auto h-20 w-20 flex items-center justify-center bg-pink-100 rounded-full mb-6">
            <svg xmlns="http://www.w3.org/2000/svg" class="h-10 w-10 text-pink-600" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
              <path stroke-linecap="round" stroke-linejoin="round" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
        </div>
        <h2 class="text-3xl font-extrabold text-gray-800 mb-3">🎉 ¡Registro Completado!</h2>
        <p class="text-lg text-gray-600 mb-8">
            Tu usuario ha sido creado exitosamente. Ya puedes iniciar sesión.
        </p>
        <p class="mt-8">
            <a href="/" class="inline-flex items-center px-6 py-3 border border-transparent text-base font-medium rounded-xl shadow-sm text-white bg-pink-500 hover:bg-pink-600 transition duration-150 ease-in-out">
                Ir a Iniciar Sesión
            </a>
        </p>
    </div>
</body>
</html>
"""

SUCCESS_HTML = """
<!doctype html>
<html lang="es">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Token</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        body { font-family: 'Inter', sans-serif; }
    </style>
</head>
<body class="bg-indigo-600 flex items-center justify-center min-h-screen p-4">
    <div class="w-full max-w-xl bg-white p-10 rounded-3xl shadow-2xl text-center border-b-4 border-green-400">
        <div class="mx-auto h-20 w-20 flex items-center justify-center bg-green-100 rounded-full mb-6">
            <svg xmlns="http://www.w3.org/2000/svg" class="h-10 w-10 text-green-600" viewBox="0 0 20 20" fill="currentColor">
              <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
            </svg>
        </div>
        <h2 class="text-3xl font-extrabold text-gray-800 mb-3">🎉 ¡Autenticación Exitosa!</h2>
        <p class="text-lg text-gray-600 mb-8">Has ingresado al sistema correctamente. Tu token es el siguiente:</p>
        <pre class="bg-green-600 text-white p-5 rounded-xl overflow-x-auto text-sm text-left shadow-lg border-l-4 border-green-300 select-all font-mono">{{ token }}</pre>
        <p class="mt-8">
            <a href="/" class="inline-flex items-center px-6 py-3 border border-transparent text-base font-medium rounded-xl shadow-sm text-white bg-green-500 hover:bg-green-600 transition duration-150 ease-in-out">
                Volver al inicio
            </a>
        </p>
    </div>
</body>
</html>
"""

FAIL_HTML = """
<!doctype html>
<html lang="es">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Error de Autenticación</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        body { font-family: 'Inter', sans-serif; }
    </style>
</head>
<body class="bg-indigo-600 flex items-center justify-center min-h-screen p-4">
    <div class="w-full max-w-lg bg-white p-10 rounded-3xl shadow-2xl text-center border-b-4 border-red-400">
        <div class="mx-auto h-20 w-20 flex items-center justify-center bg-red-100 rounded-full mb-6">
            <svg xmlns="http://www.w3.org/2000/svg" class="h-10 w-10 text-red-600" viewBox="0 0 20 20" fill="currentColor">
              <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd" />
            </svg>
        </div>
        <h2 class="text-3xl font-extrabold text-red-600 mb-3">🛑 Error de Operación</h2>
        <p class="text-lg text-gray-600 mb-8">
            Verifica tus datos. La API reportó un fallo.
        </p>
        
        <div class="mb-8 p-4 bg-red-50 rounded-xl border border-red-300">
            <p class="text-base font-semibold text-red-700 mb-3">Meme Motivacional:</p>
            <img src="{{ meme_url }}" alt="Meme de error de login" class="mx-auto rounded-lg shadow-md w-full h-auto object-cover max-h-72 border-2 border-red-400">
        </div>
        
        <p>
            <a href="/" class="inline-flex items-center px-6 py-3 border border-transparent text-base font-medium rounded-xl shadow-sm text-white bg-red-500 hover:bg-red-600 focus:outline-none focus:ring-4 focus:ring-red-300 transition duration-300 ease-in-out">
                Intentar otra vez
            </a>
        </p>
    </div>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def login():
    """Maneja la lógica de la página de inicio de sesión."""
    if request.method == "GET":
        # Muestra el formulario de login
        return render_template_string(INDEX_HTML)
    
    # POST: Enviar credenciales al endpoint remoto
    username = request.form.get("username", "")
    password = request.form.get("password", "")
    
    # Intentar la conexión con manejo de errores de red
    try:
        resp = requests.post(
            API_URL, 
            json={"username": username, "password": password}, 
            timeout=10
        )
    except requests.RequestException as e:
        # En caso de error de red (timeout, DNS, etc.)
        print(f"Error de conexión con la API: {e}")
        return render_template_string(FAIL_HTML, meme_url=MEME_URL), 502

    # Intentar parsear la respuesta JSON
    try:
        data = resp.json()
    except ValueError:
        # Si la respuesta no es un JSON válido
        data = {}

    # Buscar el token, admitiendo variantes comunes como "token" o "access_token"
    token = data.get("token") or data.get("access_token")
    
    # Si la respuesta es OK (código 2xx) Y hay un token, mostrar éxito
    if resp.ok and token:
        return render_template_string(SUCCESS_HTML, token=token)
    else:
        # Cualquier otro caso (credenciales incorrectas 401, error del servidor API 5xx, etc.)
        print(f"Fallo en la autenticación. Código de estado: {resp.status_code}")
        return render_template_string(FAIL_HTML, meme_url=MEME_URL), resp.status_code

@app.route("/register", methods=["GET", "POST"])
def register():
    """Maneja la lógica de la página de registro de usuario."""
    if request.method == "GET":
        # Muestra el formulario de registro
        return render_template_string(REGISTER_HTML)
    
    # POST: Enviar credenciales para registro al endpoint remoto
    username = request.form.get("username", "")
    password = request.form.get("password", "")
    
    # Intentar la conexión con manejo de errores de red
    try:
        resp = requests.post(
            REGISTER_API_URL, 
            json={"username": username, "password": password}, 
            timeout=10
        )
    except requests.RequestException as e:
        # En caso de error de red
        print(f"Error de conexión con la API de registro: {e}")
        return render_template_string(FAIL_HTML, meme_url=MEME_URL), 502

    # El registro es exitoso si la API responde 2xx
    if resp.ok:
        # Si el registro es exitoso, muestra la página de éxito
        return render_template_string(REGISTER_SUCCESS_HTML)
    else:
        # Cualquier otro caso (usuario ya existe, error de servidor, etc.)
        print(f"Fallo en el registro. Código de estado: {resp.status_code}")
        return render_template_string(FAIL_HTML, meme_url=MEME_URL), resp.status_code


if __name__ == "__main__":
    # Ejecutar en 0.0.0.0 para que sea accesible dentro de entornos de contenedor
    app.run(host="0.0.0.0", port=8080, debug=True)