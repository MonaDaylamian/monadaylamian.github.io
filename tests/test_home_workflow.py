from portfolio.build import build

def test_home_contains_animated_workflow(tmp_path):
    out=build(tmp_path/'dist')
    html=(out/'index.html').read_text(encoding='utf-8')
    assert 'HOW I BUILD SOLUTIONS' in html
    assert 'workflow-diagram' in html
    assert 'workflow.css' in html
    assert 'Deterministic workflows' in html
    assert 'Applied AI execution' in html
