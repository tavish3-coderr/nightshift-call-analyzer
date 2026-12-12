import csv
from datetime import datetime

import pytest

from project import (
    average_resolution_time,
    build_bar_chart,
    build_report,
    clean_text,
    count_by_field,
    count_unresolved,
    filter_calls,
    find_call_by_id,
    format_call_line,
    get_report_filename,
    get_timestamp,
    load_calls,
    make_bar,
    most_common_category,
    parse_resolution_minutes,
    save_report,
    sort_counts,
)

HEADER = [
    "call_id", "call_datetime", "shift", "category", "priority",
    "department", "status", "assigned_staff", "resolution_minutes",
]


def make_call(call_id, category, priority, status, minutes, shift="Night"):
    """Return one call dictionary for the tests."""
    return {
        "call_id": call_id,
        "call_datetime": "2026-10-02 02:01",
        "shift": shift,
        "category": category,
        "priority": priority,
        "department": "General",
        "status": status,
        "assigned_staff": "Staff-01",
        "resolution_minutes": minutes,
    }


def make_sample_calls():
    """Return a small list of calls (two have a blank resolution time)."""
    return [
        make_call("C001", "Medicine Enquiry", "Routine", "Resolved", "10"),
        make_call("C002", "Ambulance Request", "High", "Pending", "", "Day"),
        make_call("C003", "Medicine Enquiry", "Urgent", "Resolved", "20"),
        make_call("C004", "Other", "Routine", "Escalated", ""),
    ]


# ---------- Stage 1 ----------


def test_load_calls_reads_csv(tmp_path):
    file_path = tmp_path / "calls.csv"
    rows = [
        HEADER,
        ["C001", "2026-10-02 02:01", "Night", "Admission Enquiry",
         "Routine", "Admissions", "Resolved", "Staff-02", "31"],
    ]

    with file_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerows(rows)

    calls = load_calls(file_path)

    assert len(calls) == 1
    assert calls[0]["call_id"] == "C001"
    assert calls[0]["resolution_minutes"] == "31"


def test_load_calls_missing_file():
    assert load_calls("file_that_does_not_exist.csv") is None


def test_load_calls_rejects_missing_columns(tmp_path):
    file_path = tmp_path / "incomplete.csv"
    file_path.write_text("call_id,status\nC001,Resolved\n", encoding="utf-8")

    with pytest.raises(ValueError):
        load_calls(file_path)


def test_load_calls_rejects_empty_file(tmp_path):
    file_path = tmp_path / "empty.csv"
    file_path.write_text("", encoding="utf-8")

    with pytest.raises(ValueError):
        load_calls(file_path)


def test_clean_text():
    assert clean_text("  Night ") == "Night"
    assert clean_text(None) == ""


def test_find_call_by_id():
    calls = make_sample_calls()

    result = find_call_by_id(calls, " c002 ")

    assert result is not None
    assert result["call_id"] == "C002"


def test_find_call_by_id_not_found():
    assert find_call_by_id(make_sample_calls(), "C999") is None


def test_filter_calls():
    results = filter_calls(make_sample_calls(), "status", " resolved ")

    assert len(results) == 2
    assert results[0]["call_id"] == "C001"
    assert results[1]["call_id"] == "C003"


def test_filter_calls_is_case_insensitive():
    results = filter_calls(make_sample_calls(), "shift", "DAY")

    assert len(results) == 1
    assert results[0]["call_id"] == "C002"


def test_filter_calls_rejects_unsupported_field():
    with pytest.raises(ValueError):
        filter_calls(make_sample_calls(), "assigned_staff", "Staff-01")


def test_format_call_line_shows_na_for_blank_time():
    line = format_call_line(make_call("C002", "Other", "High", "Pending", ""))

    assert "ID: C002" in line
    assert "Resolution: N/A" in line


def test_format_call_line_shows_minutes():
    line = format_call_line(make_call("C001", "Other", "High", "Resolved", "31"))

    assert "Resolution: 31 mins" in line


# ---------- Stage 2 ----------


def test_count_by_field():
    counts = count_by_field(make_sample_calls(), "category")

    assert counts["Medicine Enquiry"] == 2
    assert counts["Ambulance Request"] == 1
    assert counts["Other"] == 1


def test_count_by_field_blank_value_is_unknown():
    calls = [make_call("C001", "", "High", "Pending", "")]

    counts = count_by_field(calls, "category")

    assert counts == {"Unknown": 1}


def test_count_by_field_rejects_unsupported_field():
    with pytest.raises(ValueError):
        count_by_field(make_sample_calls(), "call_id")


def test_count_unresolved():
    assert count_unresolved(make_sample_calls()) == 2
    assert count_unresolved([]) == 0


def test_parse_resolution_minutes():
    assert parse_resolution_minutes("31") == 31
    assert parse_resolution_minutes(" 12.5 ") == 12.5
    assert parse_resolution_minutes("") is None
    assert parse_resolution_minutes("   ") is None
    assert parse_resolution_minutes(None) is None
    assert parse_resolution_minutes("abc") is None
    assert parse_resolution_minutes("nan") is None
    assert parse_resolution_minutes("-5") is None


def test_average_resolution_time_ignores_blank_values():
    calls = make_sample_calls()

    assert average_resolution_time(calls) == 15


def test_average_resolution_time_rounds_to_two_decimals():
    calls = [
        make_call("C001", "Other", "High", "Resolved", "10"),
        make_call("C002", "Other", "High", "Resolved", "10"),
        make_call("C003", "Other", "High", "Resolved", "11"),
    ]

    assert average_resolution_time(calls) == 10.33


def test_average_resolution_time_with_no_valid_times():
    calls = [
        make_call("C001", "Other", "High", "Pending", ""),
        make_call("C002", "Other", "High", "Pending", "abc"),
    ]

    assert average_resolution_time(calls) is None
    assert average_resolution_time([]) is None


def test_most_common_category():
    assert most_common_category(make_sample_calls()) == ("Medicine Enquiry", 2)


def test_most_common_category_empty_list():
    assert most_common_category([]) is None


def test_sort_counts_orders_by_count_then_name():
    counts = {"B": 1, "A": 1, "C": 3}

    assert sort_counts(counts) == [("C", 3), ("A", 1), ("B", 1)]


# ---------- Stage 3 ----------


def test_make_bar():
    assert make_bar(5, 5) == "#####"
    assert make_bar(0, 5) == ""


def test_make_bar_scales_large_counts():
    assert make_bar(120, 120) == "#" * 30
    assert make_bar(60, 120) == "#" * 15
    assert make_bar(1, 120) == "#"


def test_build_bar_chart():
    counts = {"Resolved": 5, "Pending": 3, "Escalated": 2}

    chart = build_bar_chart(counts, "Calls by status")
    lines = chart.split("\n")

    assert lines[0] == "Calls by status"
    assert lines[2] == "Resolved:  ##### 5"
    assert lines[3] == "Pending:   ###   3"
    assert lines[4] == "Escalated: ##    2"


def test_build_bar_chart_lines_are_aligned():
    counts = {"Resolved": 51, "Pending": 32, "In Progress": 26, "Escalated": 11}

    chart = build_bar_chart(counts, "Calls by status")
    lines = chart.split("\n")

    assert len(lines[2]) == len(lines[3])
    assert len(lines[3]) == len(lines[4])
    assert len(lines[4]) == len(lines[5])
    assert "scaled" in lines[6]


def test_build_bar_chart_empty():
    chart = build_bar_chart({}, "Calls by shift")

    assert "no data" in chart


# ---------- Stage 4 ----------


def test_get_timestamp_format():
    stamp = get_timestamp()

    datetime.strptime(stamp, "%Y-%m-%d %H:%M:%S")


def test_build_report():
    report = build_report(make_sample_calls(), "2026-10-02 06:00:00")

    assert "SHIFT HANDOVER REPORT" in report
    assert "Generated: 2026-10-02 06:00:00" in report
    assert "Total calls: 4" in report
    assert "Unresolved calls: 2" in report
    assert "Average resolution time: 15.00 mins" in report
    assert "Most common category: Medicine Enquiry (2 calls)" in report
    assert "Routine: 2" in report
    assert "Resolved: 2" in report


def test_build_report_with_no_calls():
    report = build_report([], "2026-10-02 06:00:00")

    assert "Total calls: 0" in report
    assert "Average resolution time: N/A" in report
    assert "Most common category: N/A" in report


def test_get_report_filename():
    assert get_report_filename("") == "shift_handover_report.txt"
    assert get_report_filename("   ") == "shift_handover_report.txt"
    assert get_report_filename("night1") == "night1.txt"
    assert get_report_filename("night1.TXT") == "night1.TXT"
    assert get_report_filename("sample_calls.csv") == "sample_calls.csv.txt"


def test_save_report(tmp_path):
    file_path = tmp_path / "report.txt"
    report = build_report(make_sample_calls(), "2026-10-02 06:00:00")

    assert save_report(report, file_path) is True

    saved_text = file_path.read_text(encoding="utf-8")
    assert saved_text == report


def test_save_report_fails_safely_for_bad_folder(tmp_path):
    bad_path = tmp_path / "no_such_folder" / "report.txt"

    assert save_report("hello", bad_path) is False


# ---------- Real dataset ----------


def test_real_csv_works_with_all_stages(tmp_path):
    calls = load_calls("sample_calls.csv")

    assert len(calls) > 0

    status_counts = count_by_field(calls, "status")
    total = 0
    for label in status_counts:
        total = total + status_counts[label]
    assert total == len(calls)

    assert average_resolution_time(calls) is not None
    assert count_unresolved(calls) <= len(calls)
    assert most_common_category(calls) is not None

    chart = build_bar_chart(count_by_field(calls, "category"), "Calls by category")
    assert "Calls by category" in chart

    report = build_report(calls, get_timestamp())
    assert save_report(report, tmp_path / "real_report.txt") is True
