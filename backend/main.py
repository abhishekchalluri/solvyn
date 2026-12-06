
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from database import engine

app = FastAPI(
    title="SolarSense API",
    description="Solar Plant Intelligence and Predictive Performance Analysis System",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)

# -----------------------------------------
# HOME ENDPOINT
# -----------------------------------------

@app.get("/")
def home():
    return {
        "message": "Welcome to SolarSense",
        "status": "API is running"
    }


# -----------------------------------------
# HEALTH CHECK
# -----------------------------------------

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "SolarSense"
    }


# -----------------------------------------
# GET ALL REGISTERED SOLAR PLANTS
# -----------------------------------------

@app.get("/plants")
def get_plants():

    query = text("""
        SELECT
            p.plant_id,
            p.plant_code,
            p.plant_name,
            r.region_name,
            p.location,
            p.capacity_kw
        FROM solar_plants p
        LEFT JOIN regions r
            ON p.region_id = r.region_id
        ORDER BY p.plant_id
    """)

    with engine.connect() as connection:
        result = connection.execute(query)

        plants = []

        for row in result.mappings():
            plants.append({
                "plant_id": row["plant_id"],
                "plant_code": row["plant_code"],
                "plant_name": row["plant_name"],
                "region_name": row["region_name"],
                "location": row["location"],
                "capacity_kw": (
                    float(row["capacity_kw"])
                    if row["capacity_kw"] is not None
                    else None
                )
            })

    return {
        "total_plants": len(plants),
        "plants": plants
    }


# -----------------------------------------
# GET INDIVIDUAL SOLAR PLANT DETAILS
# -----------------------------------------

@app.get("/plants/{plant_id}")
def get_plant_details(plant_id: int):

    query = text("""
        SELECT
            p.plant_id,
            p.plant_code,
            p.plant_name,
            r.region_name,
            p.location,
            p.capacity_kw,

            (SELECT COUNT(*)
             FROM generation_records g
             WHERE g.plant_id = p.plant_id)
             AS generation_records,

            (SELECT COUNT(*)
             FROM weather_records w
             WHERE w.plant_id = p.plant_id)
             AS weather_records,

            (SELECT COUNT(*)
             FROM models m
             WHERE m.plant_id = p.plant_id)
             AS total_models

        FROM solar_plants p

        LEFT JOIN regions r
            ON p.region_id = r.region_id

        WHERE p.plant_id = :plant_id
    """)

    with engine.connect() as connection:
        result = connection.execute(
            query,
            {"plant_id": plant_id}
        )

        plant = result.mappings().first()

    if plant is None:
        raise HTTPException(
            status_code=404,
            detail="Solar plant not found"
        )

    return {
        "plant_id": plant["plant_id"],
        "plant_code": plant["plant_code"],
        "plant_name": plant["plant_name"],
        "region_name": plant["region_name"],
        "location": plant["location"],
        "capacity_kw": (
            float(plant["capacity_kw"])
            if plant["capacity_kw"] is not None
            else None
        ),
        "historical_data": {
            "generation_records": plant["generation_records"],
            "weather_records": plant["weather_records"]
        },
        "total_models": plant["total_models"]
    }

# -----------------------------------------
# GET INDIVIDUAL DEVIATION RECORDS
# -----------------------------------------

@app.get("/plants/{plant_id}/deviations")
def get_plant_deviations(plant_id: int):

    # First, check whether the plant exists
    plant_query = text("""
        SELECT plant_id, plant_name
        FROM solar_plants
        WHERE plant_id = :plant_id
    """)

    # Retrieve individual records classified as Investigate
    deviations_query = text("""
        SELECT
            pr.prediction_id,
            pr.recorded_at,
            pr.actual_ac_power,
            pr.predicted_ac_power,
            pr.absolute_error,
            pr.residual,

            d.irradiation,
            d.ambient_temperature,
            d.module_temperature,

            d.deviation

        FROM prediction_records pr

        INNER JOIN deviation_records d
            ON pr.prediction_id = d.prediction_id

        WHERE pr.plant_id = :plant_id
          AND d.deviation = 'Investigate'

        ORDER BY pr.recorded_at
    """)

    with engine.connect() as connection:

        plant = connection.execute(
            plant_query,
            {"plant_id": plant_id}
        ).mappings().first()

        if plant is None:
            raise HTTPException(
                status_code=404,
                detail="Solar plant not found"
            )

        result = connection.execute(
            deviations_query,
            {"plant_id": plant_id}
        )

        rows = result.mappings().all()

    def to_float(value):
        return float(value) if value is not None else None

    deviations = []

    for row in rows:

        deviations.append({
            "prediction_id": row["prediction_id"],

            "recorded_at": (
                row["recorded_at"].isoformat()
                if row["recorded_at"] else None
            ),

            "actual_ac_power": to_float(
                row["actual_ac_power"]
            ),

            "predicted_ac_power": to_float(
                row["predicted_ac_power"]
            ),

            "absolute_error": to_float(
                row["absolute_error"]
            ),

            "residual": to_float(
                row["residual"]
            ),

            "weather_conditions": {
                "irradiation": to_float(
                    row["irradiation"]
                ),
                "ambient_temperature": to_float(
                    row["ambient_temperature"]
                ),
                "module_temperature": to_float(
                    row["module_temperature"]
                )
            },

            "deviation": row["deviation"]
        })

    return {
        "plant_id": plant["plant_id"],
        "plant_name": plant["plant_name"],
        "total_deviations": len(deviations),
        "deviations": deviations
    }

# -----------------------------------------
# GET HISTORICAL PERFORMANCE ANALYSIS
# -----------------------------------------

@app.get("/plants/{plant_id}/analysis")
def get_plant_analysis(plant_id: int):

    query = text("""
        SELECT
            p.plant_id,
            p.plant_name,

            COUNT(pr.prediction_id) AS total_predictions,

            AVG(pr.actual_ac_power) AS average_actual_generation,

            AVG(pr.predicted_ac_power) AS average_predicted_generation,

            AVG(pr.absolute_error) AS mae,

            SQRT(
                AVG(POWER(pr.absolute_error, 2))
            ) AS rmse,

            COUNT(pr.prediction_id)
                FILTER (WHERE d.deviation = 'Normal')
                AS normal_count,

            COUNT(pr.prediction_id)
                FILTER (WHERE d.deviation = 'Investigate')
                AS investigate_count,

            MIN(pr.recorded_at) AS start_date,

            MAX(pr.recorded_at) AS end_date

        FROM solar_plants p

        LEFT JOIN prediction_records pr
            ON p.plant_id = pr.plant_id

        LEFT JOIN deviation_records d
            ON pr.prediction_id = d.prediction_id

        WHERE p.plant_id = :plant_id

        GROUP BY p.plant_id, p.plant_name
    """)

    with engine.connect() as connection:
        result = connection.execute(
            query,
            {"plant_id": plant_id}
        )

        analysis = result.mappings().first()

    if analysis is None:
        raise HTTPException(
            status_code=404,
            detail="Solar plant not found"
        )

    def to_float(value):
        return float(value) if value is not None else None

    return {
        "plant_id": analysis["plant_id"],
        "plant_name": analysis["plant_name"],

        "performance": {
            "total_predictions": analysis["total_predictions"],
            "average_actual_generation": to_float(
                analysis["average_actual_generation"]
            ),
            "average_predicted_generation": to_float(
                analysis["average_predicted_generation"]
            ),
            "mae": to_float(analysis["mae"]),
            "rmse": to_float(analysis["rmse"])
        },

        "deviations": {
            "normal": analysis["normal_count"],
            "investigate": analysis["investigate_count"]
        },

        "analysis_period": {
            "start_date": (
                analysis["start_date"].isoformat()
                if analysis["start_date"] else None
            ),
            "end_date": (
                analysis["end_date"].isoformat()
                if analysis["end_date"] else None
            )
        }
    }

    
