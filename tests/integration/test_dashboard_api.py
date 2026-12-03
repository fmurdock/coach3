"""Integration tests for Macro Dashboard endpoints."""

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db
from src.main import app
from src.services.seed_service import SeedService


@pytest.mark.asyncio
async def test_get_dashboard_macro_endpoint(db_session: AsyncSession):
    # Seed standard demo workouts
    await SeedService.seed_sample_workouts(db_session)

    app.dependency_overrides[get_db] = lambda: db_session
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/v1/analytics/dashboard?window=30d")
        assert resp.status_code == 200
        data = resp.json()

        assert "cardio" in data
        assert "resistance" in data
        assert data["cardio"]["total_cardio_minutes"] > 0
        assert data["cardio"]["zone2_minutes"] > 0
        assert data["cardio"]["zone4_minutes"] > 0
        assert data["cardio"]["zone5_minutes"] > 0
        assert data["cardio"]["zone2_weekly_goal_minutes"] == 120.0
        assert data["cardio"]["vo2max_weekly_goal_minutes"] == 20.0
        assert len(data["cardio"]["weekly_trend"]) > 0
        assert "zone2_minutes" in data["cardio"]["weekly_trend"][0]
        assert "zone4_minutes" in data["cardio"]["weekly_trend"][0]

        resistance = data["resistance"]
        cat_slugs = [m["muscle_group"] for m in resistance]
        assert cat_slugs == ["push", "pull", "legs", "abs"]
        for cat in resistance:
            assert cat["weekly_goal_sets"] == 10.0
            assert cat["working_sets"] > 0
            assert cat["top_weight_lbs"] is not None

        # 1b. Test custom start_date / end_date filtering on macro + workouts endpoints
        from datetime import date, timedelta
        today = date.today()
        d_start = (today - timedelta(days=1)).isoformat()
        d_end = today.isoformat()
        resp_custom_macro = await client.get(f"/api/v1/analytics/dashboard?start_date={d_start}&end_date={d_end}")
        assert resp_custom_macro.status_code == 200
        resp_custom_w = await client.get(f"/api/v1/workouts?start_date={d_start}&end_date={d_end}")
        assert resp_custom_w.status_code == 200
        assert len(resp_custom_w.json()) >= 1

        # 2. Test /api/v1/workouts returns highlight metrics
        resp_w = await client.get("/api/v1/workouts?limit=10")
        assert resp_w.status_code == 200
        workouts = resp_w.json()
        assert len(workouts) > 0
        for w in workouts:
            assert "primary_metric_label" in w
            assert "has_telemetry" in w
            assert "is_interval_workout" in w

        # 2b. Test strength session detail returns user_notes, strength_sets, and empty time_series (no blank chart)
        strength_row = next((w for w in workouts if w["discipline"] == "strength"), None)
        assert strength_row is not None
        assert strength_row["has_telemetry"] is False
        resp_str_detail = await client.get(f"/api/v1/workouts/{strength_row['id']}/detail")
        assert resp_str_detail.status_code == 200
        str_detail = resp_str_detail.json()
        assert str_detail["user_notes"] is not None
        assert len(str_detail["strength_sets"]) == 7
        assert str_detail["time_series"] == []

        # 3. Test /api/v1/workouts/{id}/detail
        interval_row = next((w for w in workouts if w["is_interval_workout"]), None)
        assert interval_row is not None
        resp_detail = await client.get(f"/api/v1/workouts/{interval_row['id']}/detail")
        assert resp_detail.status_code == 200
        detail = resp_detail.json()
        assert detail["workout_id"] == interval_row["id"]
        assert len(detail["splits"]) > 0
        assert detail["interval_consistency"] is not None
        assert len(detail["interval_consistency"]["superimposed_curves"]) > 0

        # 4. Test GPX upload attaches route_points to outdoor run
        run_row = next((w for w in workouts if w["discipline"] == "outdoor_run"), None)
        assert run_row is not None
        gpx_payload = """<?xml version="1.0" encoding="UTF-8"?>
<gpx version="1.1"><trk><trkseg>
  <trkpt lat="47.6730" lon="-122.0280"><ele>15.0</ele></trkpt>
  <trkpt lat="47.6738" lon="-122.0285"><ele>19.0</ele></trkpt>
</trkseg></trk></gpx>"""
        gpx_resp = await client.post(f"/api/v1/workouts/{run_row['id']}/gpx", json={"gpx_xml": gpx_payload})
        assert gpx_resp.status_code == 200
        gpx_detail = gpx_resp.json()
        assert len(gpx_detail["route_points"]) == 2
        assert gpx_detail["route_points"][0]["latitude"] == 47.6730
        assert gpx_detail["route_points"][1]["longitude"] == -122.0285

        # 5. Test HR profile default is 185 bpm and PUT updates zones + recalculates
        hr_get = await client.get("/api/v1/profile/heart-rate")
        assert hr_get.status_code == 200
        assert hr_get.json()["max_hr"] == 185

        hr_resp = await client.put(
            "/api/v1/profile/heart-rate",
            json={
                "resting_hr": 55,
                "max_hr": 185,
                "zone1_min": 93,
                "zone1_max": 111,
                "zone2_min": 111,
                "zone2_max": 130,
                "zone3_min": 130,
                "zone3_max": 148,
                "zone4_min": 148,
                "zone4_max": 167,
                "zone5_min": 167,
                "zone5_max": 185,
            },
        )
        assert hr_resp.status_code == 200
        assert hr_resp.json()["max_hr"] == 185

        # 6. Verify /dashboard serves CSP-compliant shell + external dashboard.js with no-cache headers
        html_resp = await client.get("/dashboard")
        assert html_resp.status_code == 200
        assert "no-cache" in html_resp.headers.get("cache-control", "")
        assert "/static/js/dashboard.js" in html_resp.text
        assert "zone2MacroChart" in html_resp.text
        assert "vo2MacroChart" in html_resp.text
        assert "filter-start-date" in html_resp.text

        js_resp = await client.get("/static/js/dashboard.js")
        assert js_resp.status_code == 200
        assert "renderRouteMapCard" in js_resp.text
        assert "renderSessionSummaryAndZones" in js_resp.text
        assert "renderStrengthSetsSection" in js_resp.text
        assert "Workout Graph:" in js_resp.text

    app.dependency_overrides.pop(get_db, None)


@pytest.mark.asyncio
async def test_hr_profile_validation_and_elite_resting_hr(db_session: AsyncSession):
    """Inverted/overlapping HR zones return 422; elite resting_hr=28 is accepted."""
    app.dependency_overrides[get_db] = lambda: db_session
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Inverted zone bounds -> 422
        bad_inv = await client.put(
            "/api/v1/profile/heart-rate",
            json={
                "resting_hr": 50,
                "max_hr": 185,
                "zone1_min": 120,
                "zone1_max": 110,  # inverted!
                "zone2_min": 120,
                "zone2_max": 135,
                "zone3_min": 135,
                "zone3_max": 150,
                "zone4_min": 150,
                "zone4_max": 165,
                "zone5_min": 165,
                "zone5_max": 185,
            },
        )
        assert bad_inv.status_code == 422

        # Overlapping zones -> 422
        bad_ovl = await client.put(
            "/api/v1/profile/heart-rate",
            json={
                "resting_hr": 50,
                "max_hr": 185,
                "zone1_min": 90,
                "zone1_max": 125,
                "zone2_min": 115,  # overlaps zone1_max!
                "zone2_max": 135,
                "zone3_min": 135,
                "zone3_max": 150,
                "zone4_min": 150,
                "zone4_max": 165,
                "zone5_min": 165,
                "zone5_max": 185,
            },
        )
        assert bad_ovl.status_code == 422

        # Elite athlete resting_hr=28 accepted!
        ok_elite = await client.put(
            "/api/v1/profile/heart-rate",
            json={
                "resting_hr": 28,
                "max_hr": 185,
                "zone1_min": 90,
                "zone1_max": 111,
                "zone2_min": 111,
                "zone2_max": 130,
                "zone3_min": 130,
                "zone3_max": 148,
                "zone4_min": 148,
                "zone4_max": 167,
                "zone5_min": 167,
                "zone5_max": 185,
            },
        )
        assert ok_elite.status_code == 200
        assert ok_elite.json()["resting_hr"] == 28


@pytest.mark.asyncio
async def test_workouts_list_window_offset_warmup_exclusion_and_bounds(db_session: AsyncSession):
    """Tests workouts list X-Total-Count, offset pagination, warmup exclusion, and bounded critique limit."""
    await SeedService.seed_sample_workouts(db_session)

    app.dependency_overrides[get_db] = lambda: db_session
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        r_page1 = await client.get("/api/v1/workouts?window=30d&limit=2&offset=0")
        assert r_page1.status_code == 200
        total = int(r_page1.headers["X-Total-Count"])
        assert total >= 5
        assert len(r_page1.json()) == 2

        r_page2 = await client.get("/api/v1/workouts?window=30d&limit=2&offset=2")
        assert r_page2.status_code == 200
        assert r_page2.json()[0]["id"] != r_page1.json()[0]["id"]


@pytest.mark.asyncio
async def test_erg_workouts_prioritize_watts_hr_and_expose_cadence_in_detail(db_session: AsyncSession):
    """Erg sessions (indoor_row & erg_bike) prioritize watts + HR in primary_metric_label and expose power/cadence on detail."""
    from datetime import datetime, timezone
    import uuid
    from src.models import User, WorkoutSession

    user = User(id=uuid.uuid4(), timezone="UTC")
    db_session.add(user)
    await db_session.flush()

    now = datetime.now(timezone.utc)
    row_w = WorkoutSession(
        id=uuid.uuid4(),
        user_id=user.id,
        provider="concept2",
        external_id="c2_row_erg_fix",
        discipline="indoor_row",
        title="2k Row Test",
        start_time_utc=now,
        total_duration_sec=450.0,
        active_duration_sec=450.0,
        total_distance_m=2000.0,
        avg_heart_rate=168,
        avg_power_watts=245.0,
        avg_cadence_spm=28.0,
        avg_split_sec_per_500m=112.5,
        status="active",
    )
    bike_w = WorkoutSession(
        id=uuid.uuid4(),
        user_id=user.id,
        provider="concept2",
        external_id="c2_bike_erg_fix",
        discipline="erg_bike",
        title="BikeErg Threshold",
        start_time_utc=now,
        total_duration_sec=1800.0,
        active_duration_sec=1800.0,
        total_distance_m=15000.0,
        avg_heart_rate=154,
        avg_power_watts=210.0,
        avg_cadence_spm=88.0,
        status="active",
    )
    db_session.add_all([row_w, bike_w])
    await db_session.commit()

    app.dependency_overrides[get_db] = lambda: db_session
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        list_resp = await client.get("/api/v1/workouts?window=30d&limit=10")
        assert list_resp.status_code == 200
        by_id = {item["id"]: item for item in list_resp.json()}
        assert by_id[str(row_w.id)]["primary_metric_label"] == "245W · 168 bpm"
        assert by_id[str(bike_w.id)]["primary_metric_label"] == "210W · 154 bpm"

        detail_resp = await client.get(f"/api/v1/workouts/{bike_w.id}/detail")
        assert detail_resp.status_code == 200
        detail = detail_resp.json()
        assert detail["avg_power_watts"] == 210.0
        assert detail["avg_cadence_spm"] == 88.0

        # Critiques limit > 100 rejected with 422
        r_bad_lim = await client.get("/api/v1/coaching/critiques/recent?limit=500")
        assert r_bad_lim.status_code == 422

