from app.database.connection import get_connection
from app.services import auth_service


def save_fertilizer_prediction(data, weather, fertilizer, user_id=None):
    auth_service.ensure_auth_schema()
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
        INSERT INTO fertilizer_predictions(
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
            user_id
        )
        VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """

        cursor.execute(
            query,
            (
                data.soil_type,
                data.crop_type,
                data.nitrogen,
                data.potassium,
                data.phosphorous,
                data.moisture,
                weather["temperature"],
                weather["humidity"],
                fertilizer,
                getattr(data, "city", None),
                user_id,
            )
        )

        connection.commit()

    finally:
        cursor.close()
        connection.close()
