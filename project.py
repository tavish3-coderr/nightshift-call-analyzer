import csv
from datetime import datetime

REQUIRED_COLUMNS = [
    "call_id",
    "call_datetime",
    "shift",
    "category",
    "priority",
    "department",
    "status",
    "assigned_staff",
    "resolution_minutes",
]
FIELD_NAMES = ["status", "priority", "category", "shift"]
DEFAULT_REPORT_FILE = "shift_handover_report.txt"
MAX_BAR_WIDTH = 30


def main():
    """Run the NightShift hospital helpline call analyzer."""
    filename = "sample_calls.csv"

    try:
        calls = load_calls(filename)
    except ValueError as error:
        print(f"Error: {error}")
        return

    if calls is None:
        print(f"Error: Could not find '{filename}'.")
        print("Please make sure the CSV file is in the same folder as project.py.")
        return

    print("==================================================")
    print("  NightShift - Hospital Helpline Call Analyzer")
    print("==================================================")
    print(f"Successfully loaded {len(calls)} call records.")

    while True:
        show_main_menu()
        choice = input("Enter your choice (1-8): ").strip()

        if choice == "1":
            print(f"\nTotal number of calls recorded: {len(calls)}")
        elif choice == "2":
            print("\n--- ALL CALL RECORDS ---")
            display_calls(calls)
        elif choice == "3":
            handle_search(calls)
        elif choice == "4":
            handle_filter_menu(calls)
        elif choice == "5":
            show_analysis(calls)
        elif choice == "6":
            handle_chart_menu(calls)
        elif choice == "7":
            handle_report_menu(calls)
        elif choice == "8":
            print("Exiting NightShift. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 8.")


def show_main_menu():
    """Print the main menu."""
    print("\n--- MAIN MENU ---")
    print("1. Display total number of calls")
    print("2. Display all calls")
    print("3. Search for a call by ID")
    print("4. Filter calls (by status, priority, category, or shift)")
    print("5. Show data analysis")
    print("6. Show bar charts")
    print("7. Export shift handover report (.txt)")
    print("8. Exit")


# ---------- Stage 1: loading, searching, filtering, displaying ----------


def load_calls(filename):
    """Read the CSV file into a list of dictionaries.

    Return None if the file does not exist. Raise ValueError if the file
    is empty or is missing required columns.
    """
    calls = []

    try:
        with open(filename, mode="r", newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)

            if reader.fieldnames is None:
                raise ValueError("The CSV file is empty or has no header row.")

            missing = find_missing_columns(reader.fieldnames)
            if len(missing) > 0:
                names = ", ".join(missing)
                raise ValueError(f"CSV file is missing required columns: {names}")

            for row in reader:
                calls.append(row)
    except FileNotFoundError:
        return None

    return calls


def find_missing_columns(fieldnames):
    """Return a list of required column names that are not in fieldnames."""
    missing = []
    for column in REQUIRED_COLUMNS:
        if column not in fieldnames:
            missing.append(column)
    return missing


def clean_text(value):
    """Return value as text without outer spaces. None becomes an empty string."""
    if value is None:
        return ""
    return str(value).strip()


def find_call_by_id(calls, search_id):
    """Return the first call with this call_id (ignoring case and outer spaces), or None."""
    clean_search_id = clean_text(search_id).lower()

    for call in calls:
        current_id = clean_text(call.get("call_id")).lower()
        if current_id == clean_search_id:
            return call

    return None


def filter_calls(calls, field_name, search_value):
    """Return all calls where field_name matches search_value, ignoring case.

    Raise ValueError if field_name is not one of the allowed fields.
    """
    if field_name not in FIELD_NAMES:
        raise ValueError(f"Cannot filter by '{field_name}'.")

    matching_calls = []
    clean_value = clean_text(search_value).lower()

    for call in calls:
        current_value = clean_text(call.get(field_name)).lower()
        if current_value == clean_value:
            matching_calls.append(call)

    return matching_calls


def get_field_name(choice):
    """Turn a menu choice ('1' to '4') into a field name, or None if invalid."""
    if choice == "1":
        return "status"
    elif choice == "2":
        return "priority"
    elif choice == "3":
        return "category"
    elif choice == "4":
        return "shift"
    return None


def handle_search(calls):
    """Ask for a call ID, search for it, and print the result."""
    search_id = input("Enter Call ID to search: ").strip()
    found_call = find_call_by_id(calls, search_id)

    if found_call is not None:
        print("\n--- CALL FOUND ---")
        display_single_call(found_call)
    else:
        print(f"\nNo call found with ID '{search_id}'.")


def handle_filter_menu(calls):
    """Ask which field and value to filter by, then display the matches."""
    print("\nFilter by:")
    print("1. Status (Pending, In Progress, Resolved, Escalated)")
    print("2. Priority (Routine, Urgent, High)")
    print("3. Category")
    print("4. Shift (Day, Evening, Night)")

    filter_choice = input("Choose filter type (1-4): ").strip()
    field_name = get_field_name(filter_choice)

    if field_name is None:
        print("Invalid filter option.")
        return

    search_value = input(f"Enter value for {field_name}: ").strip()
    results = filter_calls(calls, field_name, search_value)

    print(f"\n--- FILTER RESULTS ({len(results)} found) ---")
    display_calls(results)


def format_call_line(call):
    """Return one call record as a single readable line of text."""
    res_time = parse_resolution_minutes(call.get("resolution_minutes"))

    if res_time is None:
        res_display = "N/A"
    else:
        res_display = clean_text(call.get("resolution_minutes")) + " mins"

    return (
        f"ID: {clean_text(call.get('call_id'))} | "
        f"Time: {clean_text(call.get('call_datetime'))} | "
        f"Shift: {clean_text(call.get('shift'))} | "
        f"Category: {clean_text(call.get('category'))} | "
        f"Priority: {clean_text(call.get('priority'))} | "
        f"Dept: {clean_text(call.get('department'))} | "
        f"Status: {clean_text(call.get('status'))} | "
        f"Staff: {clean_text(call.get('assigned_staff'))} | "
        f"Resolution: {res_display}"
    )


def display_single_call(call):
    """Print one call record."""
    print(format_call_line(call))


def display_calls(calls):
    """Print all given call records, or a message if there are none."""
    if len(calls) == 0:
        print("No matching call records to display.")
        return

    for call in calls:
        display_single_call(call)


# ---------- Stage 2: data analysis ----------


def count_by_field(calls, field_name):
    """Return a dictionary that counts how many calls have each value of field_name.

    Blank values are counted under the label 'Unknown'.
    Raise ValueError if field_name is not one of the allowed fields.
    """
    if field_name not in FIELD_NAMES:
        raise ValueError(f"Cannot count by '{field_name}'.")

    counts = {}

    for call in calls:
        value = clean_text(call.get(field_name))
        if value == "":
            value = "Unknown"
        counts[value] = counts.get(value, 0) + 1

    return counts


def parse_resolution_minutes(value):
    """Return the resolution time as a number, or None if it is blank or invalid."""
    text = clean_text(value)
    if text == "":
        return None

    try:
        number = float(text)
    except ValueError:
        return None

    if number != number:
        return None
    if number < 0 or number == float("inf"):
        return None

    return number


def get_valid_resolution_times(calls):
    """Return a list of all valid resolution times (blank and invalid ones skipped)."""
    times = []

    for call in calls:
        minutes = parse_resolution_minutes(call.get("resolution_minutes"))
        if minutes is not None:
            times.append(minutes)

    return times


def average_resolution_time(calls):
    """Return the average resolution time rounded to 2 decimals, or None if there are no valid times."""
    times = get_valid_resolution_times(calls)

    if len(times) == 0:
        return None

    return round(sum(times) / len(times), 2)


def count_unresolved(calls):
    """Return how many calls have a status other than 'Resolved'."""
    unresolved = 0

    for call in calls:
        status = clean_text(call.get("status")).lower()
        if status != "resolved":
            unresolved = unresolved + 1

    return unresolved


def comes_first(item_a, item_b):
    """Return True if item_a should be listed before item_b.

    Each item is a (label, count) pair. Bigger counts come first,
    and equal counts are ordered A to Z by label.
    """
    if item_a[1] != item_b[1]:
        return item_a[1] > item_b[1]
    return item_a[0] < item_b[0]


def sort_counts(counts):
    """Return a list of (label, count) pairs sorted from biggest count to smallest."""
    items = []
    for label in counts:
        items.append((label, counts[label]))

    for start in range(len(items)):
        best = start
        for other in range(start + 1, len(items)):
            if comes_first(items[other], items[best]):
                best = other
        temp = items[start]
        items[start] = items[best]
        items[best] = temp

    return items


def most_common_category(calls):
    """Return (category, count) for the most common category, or None if there are no calls."""
    items = sort_counts(count_by_field(calls, "category"))

    if len(items) == 0:
        return None

    return items[0]


def format_average(average):
    """Return the average resolution time as text (N/A if there is none)."""
    if average is None:
        return "N/A"
    return f"{average:.2f} mins"


def format_most_common(result):
    """Return the most common category result as text (N/A if there is none)."""
    if result is None:
        return "N/A"
    return f"{result[0]} ({result[1]} calls)"


def format_count_lines(counts):
    """Return a list of text lines like '  Resolved: 51', biggest count first."""
    lines = []

    for label, count in sort_counts(counts):
        lines.append(f"  {label}: {count}")

    return lines


def show_analysis(calls):
    """Print the data analysis for all calls."""
    print("\n--- DATA ANALYSIS ---")
    print(f"Total calls: {len(calls)}")
    print(f"Unresolved calls: {count_unresolved(calls)}")
    print(f"Average resolution time: {format_average(average_resolution_time(calls))}")
    print(f"Most common category: {format_most_common(most_common_category(calls))}")

    for field_name in FIELD_NAMES:
        print(f"\nCalls by {field_name}:")
        for line in format_count_lines(count_by_field(calls, field_name)):
            print(line)


# ---------- Stage 3: text bar charts ----------


def make_bar(count, max_count):
    """Return a bar of '#' characters, scaled down if max_count is bigger than MAX_BAR_WIDTH."""
    if count <= 0 or max_count <= 0:
        return ""

    if max_count <= MAX_BAR_WIDTH:
        return "#" * count

    length = count * MAX_BAR_WIDTH // max_count
    if length < 1:
        length = 1

    return "#" * length


def longest_label_length(labels):
    """Return the length of the longest text in a list of labels (0 if empty)."""
    longest = 0

    for label in labels:
        if len(label) > longest:
            longest = len(label)

    return longest


def build_bar_chart(counts, title):
    """Return a text bar chart (one string) for a dictionary of counts."""
    items = sort_counts(counts)

    if len(items) == 0:
        return f"{title}\n(no data)"

    max_count = items[0][1]
    label_width = longest_label_length(counts) + 1
    count_width = len(str(max_count))

    if max_count < MAX_BAR_WIDTH:
        bar_width = max_count
    else:
        bar_width = MAX_BAR_WIDTH

    lines = [title, "-" * len(title)]

    for label, count in items:
        label_text = label + ":"
        bar = make_bar(count, max_count)
        count_text = str(count).rjust(count_width)
        lines.append(f"{label_text:<{label_width}} {bar:<{bar_width}} {count_text}")

    if max_count > MAX_BAR_WIDTH:
        lines.append(f"(Bars are scaled: the longest bar is {max_count} calls.)")

    return "\n".join(lines)


def handle_chart_menu(calls):
    """Ask which bar chart to show and print it."""
    print("\nShow bar chart for:")
    print("1. Status")
    print("2. Priority")
    print("3. Category")
    print("4. Shift")
    print("5. All four charts")

    chart_choice = input("Choose chart (1-5): ").strip()

    if chart_choice == "5":
        for field_name in FIELD_NAMES:
            show_chart(calls, field_name)
        return

    field_name = get_field_name(chart_choice)

    if field_name is None:
        print("Invalid chart option.")
        return

    show_chart(calls, field_name)


def show_chart(calls, field_name):
    """Print the bar chart for one field."""
    counts = count_by_field(calls, field_name)
    print()
    print(build_bar_chart(counts, f"Calls by {field_name}"))


# ---------- Stage 4: shift handover report ----------


def get_timestamp():
    """Return the current date and time as text."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def build_report(calls, timestamp):
    """Return the shift handover report as one string."""
    lines = []
    lines.append("=" * 50)
    lines.append("NIGHTSHIFT - SHIFT HANDOVER REPORT")
    lines.append("=" * 50)
    lines.append(f"Generated: {timestamp}")
    lines.append("")
    lines.append(f"Total calls: {len(calls)}")
    lines.append(f"Unresolved calls: {count_unresolved(calls)}")
    lines.append(f"Average resolution time: {format_average(average_resolution_time(calls))}")
    lines.append(f"Most common category: {format_most_common(most_common_category(calls))}")
    lines.append("")
    lines.append("Priority counts:")
    lines.extend(format_count_lines(count_by_field(calls, "priority")))
    lines.append("")
    lines.append("Status breakdown:")
    lines.extend(format_count_lines(count_by_field(calls, "status")))
    lines.append("")
    lines.append("End of report.")

    return "\n".join(lines) + "\n"


def get_report_filename(user_text):
    """Return the file name to save to: the default if blank, and always ending in .txt."""
    name = user_text.strip()

    if name == "":
        return DEFAULT_REPORT_FILE

    if not name.lower().endswith(".txt"):
        name = name + ".txt"

    return name


def save_report(report_text, filename):
    """Write the report to a text file. Return True if saved, False if it failed."""
    try:
        with open(filename, mode="w", encoding="utf-8") as file:
            file.write(report_text)
    except OSError:
        return False

    return True


def handle_report_menu(calls):
    """Ask for a file name, then build, show, and save the handover report."""
    user_text = input(f"Report file name (press Enter for {DEFAULT_REPORT_FILE}): ")
    filename = get_report_filename(user_text)

    report = build_report(calls, get_timestamp())
    print()
    print(report)

    if save_report(report, filename):
        print(f"Report saved to '{filename}'.")
    else:
        print(f"Error: could not save the report to '{filename}'.")


if __name__ == "__main__":
    main()
