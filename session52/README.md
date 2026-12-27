# Sesión 52 | Validación de recuperación y reconciliación

Python 3 con SQLite 3.24+; no se requieren credenciales ni paquetes.
Desde session52:

    python3 -m unittest -v
    python3 reconcile.py equal-count --replay
    python3 reconcile.py gap
    python3 reconcile.py gap --replay
    python3 reconcile.py conflict --replay
    python3 reconcile.py duplicate --replay
    python3 reconcile.py clean

El caso nominal y gap tras replay devuelven 0 (PASS_DATA_ONLY). Los demás
devuelven 2 (HOLD). En gap con replay: primero se agrega una operación,
luego cero; los totales son c1=30 y c2=5. No se procesan efectos externos.
El ID y el efecto son la misma fila de evento en este modelo simplificado.
No uses un backup de producción; todo es sintético y se elimina al salir.

Evidencias: salidas, cálculo del RPO observado bajo supuestos explícitos,
acciones para las diferencias y criterio para cerrar el incidente.
