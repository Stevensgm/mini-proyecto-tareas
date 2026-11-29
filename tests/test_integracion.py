import logging
from datetime import date


def test_flujo_completo_de_tareas(client):
    fecha = date.today().isoformat()

    client.post("/crear", data={
        "tarea": "Primera",
        "fecha_limite": fecha
    })

    client.post("/crear", data={
        "tarea": "Segunda",
        "fecha_limite": fecha
    })

    client.post("/editar/1", data={
        "tarea": "Primera actualizada"
    })

    client.get("/eliminar/2")

    response = client.get("/")
    contenido = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Primera actualizada" in contenido
    assert "Segunda" not in contenido


def test_solicitud_genera_log_con_estado_y_duracion(client, caplog):
    with caplog.at_level(logging.INFO, logger="app"):
        response = client.get("/api/tareas")

    assert response.status_code == 200
    assert any(
        "event=http_request method=GET path=/api/tareas status=200 duration_ms="
        in record.getMessage()
        for record in caplog.records
    )