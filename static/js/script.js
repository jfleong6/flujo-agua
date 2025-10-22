let conectado = false;

document.addEventListener("DOMContentLoaded", async () => {
    await verificarEstado();

    const btnConexion = document.getElementById("btnConexion");
    const modal = document.getElementById("modalPuertos");

    btnConexion.addEventListener("click", () => {
        if (conectado) desconectar();
        else abrirModal();
    });

    document.getElementById("btnCerrarModal").addEventListener("click", () => modal.style.display = "none");
    document.getElementById("btnConectarPuerto").addEventListener("click", conectarPuerto);

    document.getElementById("btnEnviar").addEventListener("click", enviarCantidad);
    document.getElementById("btnIniciar").addEventListener("click", iniciarProceso);

    setInterval(actualizarDatos, 1000);
});

// ===== FUNCIONES =====
async function verificarEstado() {
    const res = await fetch("/estado");
    const data = await res.json();
    conectado = data.conectado;
    actualizarBoton();
}

function actualizarBoton() {
    const btn = document.getElementById("btnConexion");
    if (conectado) {
        btn.textContent = "❌ Desconectar";
        btn.style.background = "#ff4d4d";
        btn.style.color = "white";
    } else {
        btn.textContent = "🔌 Conectar";
        btn.style.background = "white";
        btn.style.color = "#0078d4";
    }
}

async function abrirModal() {
    const modal = document.getElementById("modalPuertos");
    const lista = document.getElementById("listaPuertos");
    lista.innerHTML = "";

    const res = await fetch("/puertos");
    const puertos = await res.json();

    if (puertos.length === 0) {
        lista.innerHTML = "<option>No hay puertos</option>";
    } else {
        puertos.forEach(p => {
            const opt = document.createElement("option");
            opt.textContent = p;
            opt.value = p;
            lista.appendChild(opt);
        });
    }
    modal.style.display = "flex";
}

async function conectarPuerto() {
    const puerto = document.getElementById("listaPuertos").value;
    const res = await fetch("/conectar", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ puerto })
    });
    const data = await res.json();
    if (data.status === "ok") {
        conectado = true;
        document.getElementById("modalPuertos").style.display = "none";
    } else {
        alert("Error: " + data.msg);
    }
    actualizarBoton();
}

async function desconectar() {
    await fetch("/desconectar", { method: "POST" });
    conectado = false;
    actualizarBoton();
}

async function actualizarDatos() {
    if (!conectado) return;

    const res = await fetch("/datos");
    const datos = await res.json();

    document.getElementById("peso").textContent = datos.peso.toFixed(2);
    document.getElementById("nivel").textContent = datos.nivel.toFixed(2);
    document.getElementById("flujo").textContent = datos.flujo.toFixed(2);
    document.getElementById("bomba").textContent = datos.bomba;

    const nivel = Math.min(100, Math.max(0, datos.nivel));
    document.getElementById("agua").style.height = `${nivel}%`;
}

async function enviarCantidad() {
    const valor = document.getElementById("cantidad").value;
    await fetch("/control", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ accion: "cantidad", valor })
    });
}

async function iniciarProceso() {
    await fetch("/control", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ accion: "iniciar" })
    });
}
