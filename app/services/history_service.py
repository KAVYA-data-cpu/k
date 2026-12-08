from app.database.connection import get_connection
from app.services import auth_service


def get_history(user_id=None):
    auth_service.ensure_auth_schema()
    connection = get_connection()
    cursor = connection.cursor()

    try:
        if user_id is not None:
            query = """
            SELECT
                id,
                nitrogen,
                phosphorus,
                potassium,
                temperature,
                humidity,
                ph,
                rainfall,
                recommended_crop,
                city,
                predicted_at
            FROM crop_predictions
            WHERE user_id = %s
            ORDER BY id DESC;
            """
            cursor.execute(query, (user_id,))
        else:
            query = """
            SELECT
                id,
                nitrogen,
                phosphorus,
                potassium,
                temperature,
                humidity,
                ph,
                rainfall,
                recommended_crop,
                city,
                predicted_at
            FROM crop_predictions
            WHERE user_id IS NULL
            ORDER BY id DESC;
            """
            cursor.execute(query)

        rows = cursor.fetchall()

        history = []

        for row in rows:
            history.append({
                "id": row[0],
                "nitrogen": row[1],
                "phosphorus": row[2],
                "potassium": row[3],
                "temperature": row[4],
                "humidity": row[5],
                "ph": row[6],
                "rainfall": row[7],
                "recommended_crop": row[8],
                "city": row[9],
                "predicted_at": str(row[10])
            })

        return history

    finally:
        cursor.close()
        connection.close()
