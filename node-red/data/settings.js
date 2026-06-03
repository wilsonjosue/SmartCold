/**
 * ===========================================================================
 * SmartCold IoT — Configuración de Node-RED
 * ===========================================================================
 * 
 * Personalización del runtime de Node-RED para el proyecto SmartCold.
 * Se monta como volumen en /data/settings.js dentro del contenedor.
 */

module.exports = {
    // ── Interfaz web ─────────────────────────────────────────────────────
    uiPort: process.env.PORT || 1880,
    uiHost: "0.0.0.0",

    // ── Directorio de flujos ─────────────────────────────────────────────
    userDir: "/data",
    flowFile: "flows.json",

    // ── Editor ───────────────────────────────────────────────────────────
    editorTheme: {
        page: {
            title: "SmartCold IoT — Node-RED"
        },
        header: {
            title: "SmartCold IoT"
        },
        palette: {},
        projects: {
            enabled: false
        }
    },

    // ── Logging ──────────────────────────────────────────────────────────
    logging: {
        console: {
            level: "info",
            metrics: false,
            audit: false
        }
    },

    // ── Funciones globales disponibles en nodos Function ──────────────────
    functionGlobalContext: {
        // Objetos accesibles desde global.get() en nodos Function
    },

    // ── Seguridad (deshabilitada para entorno académico) ─────────────────
    // adminAuth: { ... },

    // ── Contexto de almacenamiento ───────────────────────────────────────
    contextStorage: {
        default: {
            module: "memory"
        }
    }
};
