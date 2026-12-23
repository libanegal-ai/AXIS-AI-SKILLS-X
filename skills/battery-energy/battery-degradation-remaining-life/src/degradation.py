"""Deterministic descriptive degradation reference; not a validated ageing model."""
from datetime import datetime, timezone

def analyse(payload):
    required = {"asset_ref", "chemistry", "application", "rated_capacity_kwh", "observations"}
    if not isinstance(payload, dict) or set(payload) - (required | {"end_of_life_retention_fraction", "minimum_observations", "minimum_span_days"}) or not required.issubset(payload):
        raise ValueError("invalid input fields")
    rated = payload["rated_capacity_kwh"]
    if not isinstance(rated, (int, float)) or isinstance(rated, bool) or rated <= 0:
        raise ValueError("rated capacity must be positive")
    obs = payload["observations"]
    if not isinstance(obs, list) or len(obs) < 2:
        raise ValueError("at least two observations required")
    rows, flags = [], []
    for item in obs:
        if set(item) - {"timestamp", "measured_capacity_kwh", "source_ref", "cycle_count"} or not {"timestamp","measured_capacity_kwh","source_ref"}.issubset(item):
            raise ValueError("invalid observation fields")
        if not item["source_ref"] or item["measured_capacity_kwh"] <= 0:
            raise ValueError("invalid observation value or source")
        raw = item["timestamp"]
        try:
            dt = datetime.fromisoformat(raw.replace("Z","+00:00"))
        except (ValueError, AttributeError):
            raise ValueError("timestamp must be ISO-8601")
        if dt.tzinfo is None:
            raise ValueError("timestamp timezone required")
        rows.append((dt.astimezone(timezone.utc), float(item["measured_capacity_kwh"]), item["source_ref"]))
    rows.sort(key=lambda x:x[0])
    if len({r[0] for r in rows}) != len(rows):
        raise ValueError("duplicate observation timestamps")
    if any(r[1] > rated * 1.2 for r in rows):
        flags.append("capacity_above_120_percent_of_declared_rated_capacity_review")
    ret = [{"timestamp":r[0].isoformat(),"retention_fraction":r[1]/rated,"source_ref":r[2]} for r in rows]
    min_n = payload.get("minimum_observations",3)
    span_days = (rows[-1][0]-rows[0][0]).total_seconds()/86400
    trend = None
    scenario = None
    status = "insufficient_evidence"
    if len(rows) >= min_n and span_days >= payload.get("minimum_span_days",30) and len(rows) >= 3:
        x = [(r[0]-rows[0][0]).total_seconds()/86400 for r in rows]
        y = [r[1]/rated for r in rows]
        xm, ym = sum(x)/len(x), sum(y)/len(y)
        denom = sum((v-xm)**2 for v in x)
        if denom:
            slope = sum((a-xm)*(b-ym) for a,b in zip(x,y))/denom
            intercept = ym-slope*xm
            ss_tot = sum((v-ym)**2 for v in y)
            ss_res = sum((b-(intercept+slope*a))**2 for a,b in zip(x,y))
            r2 = 1.0 if ss_tot == 0 and ss_res == 0 else (None if ss_tot == 0 else 1-ss_res/ss_tot)
            trend = {"method":"ordinary_least_squares_descriptive_linear_fit","slope_retention_per_day":slope,"slope_retention_per_30_days":slope*30,"r_squared":r2,"observation_count":len(rows),"span_days":span_days}
            status = "trend_estimated"
            threshold = payload.get("end_of_life_retention_fraction")
            if threshold is not None:
                if not 0 < threshold < 1:
                    raise ValueError("end-of-life threshold must be between 0 and 1")
                current = y[-1]
                if slope < 0 and current > threshold:
                    days = (threshold-current)/slope
                    scenario = {"method":"linear_extrapolation_scenario_not_prediction","threshold_fraction":threshold,"estimated_days_to_threshold":days,"estimated_date_from_last_observation":(rows[-1][0].timestamp()+days*86400)}
                    status = "rul_scenario_available"
                else:
                    flags.append("rul_not_calculated_non_declining_trend_or_threshold_already_reached")
    else:
        flags.append("insufficient_observation_count_or_time_span_for_trend")
    if trend and trend["r_squared"] is not None and trend["r_squared"] < 0.5:
        flags.append("weak_linear_fit_review_required")
        status = "review_required"
        scenario = None
    return {"status":status,"asset_ref":payload["asset_ref"],"retention_observations":ret,"trend":trend,"rul_scenario":scenario,"flags":flags,"assumptions":["Rated capacity is caller-declared and not independently verified.","Capacity retention is measured capacity divided by declared rated capacity.","Linear fit is descriptive and may not represent nonlinear ageing or changing operating conditions."],"human_review_required":True,"verification_state":"not_verified"}
