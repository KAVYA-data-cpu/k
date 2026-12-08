from app.database.connection import get_connection
from app.services import auth_service


def save_prediction(data, crop, user_id=None):
    auth_service.ensure_auth_schema()
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
        INSERT INTO crop_predictions(
            nitrogen,
            phosphorus,
            potassium,
            temperature,
            humidity,
            ph,
            rainfall,
            recommended_crop,
            city,
            user_id
        )
        VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """

        cursor.execute(
            query,
            (
                data.N,
                data.P,
                data.K,
                data.temperature,
                data.humidity,
                data.ph,
                data.rainfall,
                crop,
                getattr(data, "city", None),
                user_id,
            )
        )

        connection.commit()

    finally:
        cursor.close()
        connection.close()
