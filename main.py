from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi_wsgi import WSGIAdapter

app = FastAPI()

# CORS para Netlify o cualquier frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # podés poner tu URL de Netlify
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Datos en memoria (simula base de datos) ---
productos = []
ventas = []
encargos = []

# --- Rutas ---
@app.get("/api/health")
async def health():
    return {"status": "ok"}

@app.get("/api/productos")
async def get_productos():
    return productos

@app.post("/api/productos")
async def add_producto(prod: dict):
    productos.append(prod)
    return {"status": "ok", "producto": prod}

@app.get("/api/ventas")
async def get_ventas():
    return ventas

@app.post("/api/ventas")
async def add_venta(venta: dict):
    # Si no hay stock suficiente, agregar a encargos
    prod = next((p for p in productos if p["id"] == venta["producto_id"]), None)
    if prod:
        if venta.get("cantidad", 0) > prod.get("cantidad", 0):
            encargos.append(venta)
            return {"status": "encargo", "venta": venta}
        else:
            prod["cantidad"] -= venta.get("cantidad", 0)
            ventas.append(venta)
            return {"status": "venta", "venta": venta}
    return {"status": "error", "msg": "Producto no encontrado"}

@app.get("/api/encargos")
async def get_encargos():
    return encargos

# --- Adaptador WSGI para PythonAnywhere ---
application = WSGIAdapter(app)
