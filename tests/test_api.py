def test_track_token_idempotent(client):
    mint = "So11111111111111111111111111111111111111112"
    first = client.post("/track/token", json={"mint": mint})
    second = client.post("/track/token", json={"mint": mint})

    assert first.status_code == 200
    assert first.json()["status"] == "tracking_started"
    assert second.status_code == 200
    assert second.json()["status"] == "already_tracking"


def test_ingest_detect_and_get_alerts(client):
    mint = "TokenMint1111111111111111111111111111111111"

    events = [
        {
            "signature": "sig1",
            "slot": 100,
            "token_mint": mint,
            "wallet_address": "w1",
            "event_type": "SWAP_BUY",
            "amount_ui": 10.0,
            "priority_fee_lamports": 1000,
        },
        {
            "signature": "sig2",
            "slot": 100,
            "token_mint": mint,
            "wallet_address": "w2",
            "event_type": "SWAP_SELL",
            "amount_ui": 8.0,
            "priority_fee_lamports": 1200,
        },
    ]

    for event in events:
        response = client.post("/ingest/event", json=event)
        assert response.status_code == 200
        assert response.json()["status"] == "ok"

    detect = client.post(f"/detect/bundle/{mint}")
    assert detect.status_code == 200
    payload = detect.json()
    assert payload["severity"] in {"LOW", "MEDIUM", "HIGH", "CRITICAL"}
    assert "alert_id" in payload

    alerts = client.get("/alerts", params={"limit": 5})
    assert alerts.status_code == 200
    data = alerts.json()
    assert len(data) >= 1
    assert data[0]["token_mint"] == mint


def test_score_signal_and_online_weight_update(client):
    payload = {
        "token_mint": "TokenMintScore11111111111111111111111111111",
        "wallet_cluster_quality": 0.9,
        "entry_timing_quality": 0.8,
        "bundler_participation": 0.6,
        "funding_source_risk": 0.2,
        "historical_pattern_win_rate": 0.7,
        "liquidity_volatility_context": 0.5,
    }
    score_resp = client.post("/score/signal", json=payload)
    assert score_resp.status_code == 200
    score_data = score_resp.json()
    assert 0 <= score_data["score"] <= 1

    obs_id = score_data["observation_id"]
    before = client.get("/score/weights").json()

    update_resp = client.post(f"/score/outcome/{obs_id}", json={"outcome": 1})
    assert update_resp.status_code == 200
    assert update_resp.json()["status"] == "updated"

    after = client.get("/score/weights").json()
    assert after["wallet_cluster_quality"] >= before["wallet_cluster_quality"]


def test_weekly_kpi_recompute_and_fetch(client):
    payload = {
        "token_mint": "TokenMintKPI111111111111111111111111111111",
        "wallet_cluster_quality": 0.9,
        "entry_timing_quality": 0.8,
        "bundler_participation": 0.7,
        "funding_source_risk": 0.1,
        "historical_pattern_win_rate": 0.7,
        "liquidity_volatility_context": 0.4,
    }
    score = client.post('/score/signal', json=payload).json()
    obs_id = score['observation_id']
    client.post(f'/score/outcome/{obs_id}', json={"outcome": 1, "roi_1h": 0.03, "roi_6h": 0.08, "roi_24h": 0.12})

    recompute = client.post('/kpi/weekly/recompute')
    assert recompute.status_code == 200
    body = recompute.json()
    assert 'kpi' in body
    assert 'new_score_threshold' in body

    latest = client.get('/kpi/latest')
    assert latest.status_code == 200
    assert 'alert_precision' in latest.json()


def test_cluster_wallet_rotation_assigns_inherited_entity(client):
    source_wallet = "source_wallet_1"
    destination_wallet = "new_wallet_1"

    ingest = client.post(
        "/cluster/ingest-transfer",
        json={
            "source_wallet": source_wallet,
            "destination_wallet": destination_wallet,
            "token_mint": "So11111111111111111111111111111111111111112",
            "amount_ui": 100.0,
            "slot": 12345,
            "source_suspicion_score": 0.9,
            "source_skill_score": 0.7,
        },
    )
    assert ingest.status_code == 200
    data = ingest.json()
    assert data["wallet_address"] == destination_wallet
    assert data["inherited_from"] == source_wallet
    assert data["inherited_score"] > 0

    source_entity = client.get(f"/cluster/entity/{source_wallet}").json()["entity_id"]
    dest_entity = client.get(f"/cluster/entity/{destination_wallet}").json()["entity_id"]
    assert source_entity == dest_entity

    members = client.get(f"/cluster/members/{source_entity}").json()
    assert source_wallet in members["wallets"]
    assert destination_wallet in members["wallets"]


def test_retrain_endpoint_updates_weights(client):
    payload = {
        "token_mint": "TokenMintRetrain111111111111111111111111111",
        "wallet_cluster_quality": 1.0,
        "entry_timing_quality": 0.8,
        "bundler_participation": 0.7,
        "funding_source_risk": 0.1,
        "historical_pattern_win_rate": 0.9,
        "liquidity_volatility_context": 0.4,
    }
    obs = client.post('/score/signal', json=payload).json()
    client.post(f"/score/outcome/{obs['observation_id']}", json={"outcome": 1, "roi_1h": 0.01, "roi_6h": 0.04, "roi_24h": 0.08})

    resp = client.post('/score/retrain', params={'window_days': 30})
    assert resp.status_code == 200
    body = resp.json()
    assert body['status'] == 'retrained'
    assert 'weights' in body
