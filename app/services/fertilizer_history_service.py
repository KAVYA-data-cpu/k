from app.database.connection import get_connection
from app.services import auth_service


def get_fertilizer_history(user_id=None):
    auth_service.ensure_auth_schema()
    connection = get_connection()
    cursor = connection.cursor()

    try:
        if user_id is not None:
            query = """
            SELECT
                id,
                soil_type,
                crop_type,
                nitrogen,
                potassium,
                phosphorous,
                moisture,
                temperature,
                humidity,
                recommended_fertilizer,
                city,
                predicted_at
            FROM fertilizer_predictions
            WHERE user_id = %s
            ORDER BY id DESC;
            """
            cursor.execute(query, (user_id,))
        else:
            query = """
            SELECT
                id,
                soil_type,
                crop_type,
                nitrogen,
                potassium,
                phosphorous,
                moisture,
                temperature,
                humidity,
                recommended_fertilizer,
                city,
                predicted_at
            FROM fertilizer_predictions
            WHERE user_id IS NULL
            ORDER BY id DESC;
            """
            cursor.execute(query)

        rows = cursor.fetchall()

        history = []

        for row in rows:
            history.append({
                "id": row[0],
                "soil_type": row[1],
                "crop_type": row[2],
                "nitrogen": row[3],
                "potassium": row[4],
                "phosphorous": row[5],
                "moisture": row[6],
                "temperature": row[7],
                "humidity": row[8],
                "recommended_fertilizer": row[9],
                "city": row[10],
                "predicted_at": str(row[11])
            })

        return history

    finally:
        cursor.close()
        connection.close()
