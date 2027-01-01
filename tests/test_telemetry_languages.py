from pixel_studio.telemetry.language_stats import aggregate_languages

def test_language_aggregation_order():
    nodes = [
        {"languages": {"edges": [{"size": 100, "node": {"name": "HTML", "color": "#e34c26"}}, {"size": 500, "node": {"name": "Python", "color": "#3572A5"}}]}},
        {"languages": {"edges": [{"size": 300, "node": {"name": "Python", "color": "#3572A5"}}]}},
    ]
    res = aggregate_languages(nodes)
    assert res[0].name == "Python" and res[0].bytes == 800
    assert res[1].name == "HTML" and res[1].bytes == 100
