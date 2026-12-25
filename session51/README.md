# Sesión 51 | Ensayo de recuperación regional

Desde session51/, con Python 3 y sin credenciales:

    python3 -m unittest -v
    python3 dr_drill.py
    python3 dr_drill.py --lag 301
    python3 dr_drill.py --writer-unfenced
    python3 dr_drill.py --standby-not-ready
    python3 dr_drill.py --dns-delay 720

Esperado: 300 s y salida 0 en el caso nominal; HOLD y salida 2
sin promoción ni cambio de tráfico en los tres casos bloqueados;
930 s y salida 1 si el tráfico converge fuera de objetivo.

El retraso es un dato sintético, no una medición del RPO. En un ensayo
real se cotejan los identificadores de transacciones confirmadas con
los registros recuperados. El fencing es una condición de entrada,
no algo que este programa implementa. No conecta a ningún proveedor.

Evidencias: salidas, estimación del impacto, quién aprobaría promoción,
comparación del orden de pasos y propuesta de failback con un solo escritor.
No publiques datos de clientes, identificadores internos ni archivos sensibles.
Sin servicios Cloud ni dependencias externas; limpia solo copias temporales.
