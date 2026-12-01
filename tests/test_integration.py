from src.data_loader import load_dataset
from src.preprocessing import preprocess_data, generate_quality_report
from src.analysis.consumption import analyze_consumption
from src.analysis.acquisition import analyze_acquisition
from src.analysis.impact import analyze_academic_impact
from dashboard.app import filter_data


def test_pipeline():
    data = preprocess_data(load_dataset())
    assert len(data) == 50
    assert not generate_quality_report(data)["errors"]
    assert analyze_consumption(data)["n"] == 50
    assert analyze_acquisition(data)["n"] == 50
    assert analyze_academic_impact(data)["any"]["n"] == 50
    assert filter_data(data, faculties=["FIEC"])["facultad"].eq("FIEC").all()
    assert filter_data(data, faculties=["X"]).empty
