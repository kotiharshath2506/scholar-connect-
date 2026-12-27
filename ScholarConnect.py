"""ScholarConnect: a simple scholarship finder for students.

This project uses only Python's standard library and is designed to run in IDLE.
The included scholarships are fictional examples; replace them with verified
opportunities and their official sources before relying on the results.
"""

import json
from pathlib import Path


DATA_FILE = Path(__file__).with_name("scholarships.json")

SAMPLE_SCHOLARSHIPS = [
    {
        "name": "Demo STEM Achievement Award",
        "sponsor": "ScholarConnect Demo Foundation",
        "levels": ["Undergraduate"],
        "fields": ["Science", "Technology", "Engineering", "Mathematics"],
        "regions": ["Any"],
        "max_income": 60000,
        "min_marks": 75,
        "deadline": "2027-06-30",
        "url": "",
    },
    {
        "name": "Demo First-Generation Student Grant",
        "sponsor": "ScholarConnect Demo Foundation",
        "levels": ["Any"],
        "fields": ["Any"],
        "regions": ["Any"],
        "max_income": 40000,
        "min_marks": 0,
        "deadline": "2027-08-15",
        "url": "",
    },
    {
        "name": "Demo Community Leadership Scholarship",
        "sponsor": "Learning Together Demo Fund",
        "levels": ["Undergraduate", "Postgraduate"],
        "fields": ["Any"],
        "regions": ["Any"],
        "max_income": None,
        "min_marks": 70,
        "deadline": "2027-05-31",
        "url": "",
    },
    {
        "name": "Demo Arts and Humanities Bursary",
        "sponsor": "Open Pages Demo Trust",
        "levels": ["Undergraduate", "Postgraduate"],
        "fields": ["Arts", "Humanities", "Literature"],
        "regions": ["Any"],
        "max_income": 50000,
        "min_marks": 65,
        "deadline": "2027-07-20",
        "url": "",
    },
]


def load_scholarships():
    """Load saved scholarships, or return the built-in demo list."""
    if not DATA_FILE.exists():
        return [scholarship.copy() for scholarship in SAMPLE_SCHOLARSHIPS]

    try:
        with DATA_FILE.open("r", encoding="utf-8") as data_file:
            scholarships = json.load(data_file)
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(
            "Could not read scholarships.json. Check that it is valid JSON "
            "or move it aside to start with the demo list."
        ) from error

    if not isinstance(scholarships, list) or not all(
        isinstance(item, dict) for item in scholarships
    ):
        raise ValueError(
            "scholarships.json must contain a JSON list of scholarship records."
        )
    return scholarships


def save_scholarships(scholarships):
    """Save scholarship records next to this Python file."""
    with DATA_FILE.open("w", encoding="utf-8") as data_file:
        json.dump(scholarships, data_file, indent=2, ensure_ascii=False)


def ask_text(prompt):
    """Ask for a non-empty answer."""
    while True:
        answer = input(prompt).strip()
        if answer:
            return answer
        print("Please enter a value.")


def ask_number(prompt, minimum, maximum=None):
    """Ask for a number within the requested range."""
    while True:
        try:
            value = float(input(prompt).strip())
        except ValueError:
            print("Please enter a number.")
            continue

        if value < minimum or (maximum is not None and value > maximum):
            if maximum is None:
                print("Enter a value of at least {}.".format(minimum))
            else:
                print("Enter a value from {} to {}.".format(minimum, maximum))
            continue
        return value


def split_choices(answer):
    """Convert a comma-separated answer into a list of trimmed values."""
    return [choice.strip() for choice in answer.split(",") if choice.strip()]


def ask_profile():
    """Collect the information used to find matching scholarships."""
    print("\nEnter your details. Use the same currency units as scholarship records.")
    profile = {
        "name": ask_text("Your name: "),
        "level": ask_text("Study level (for example, Undergraduate): "),
        "fields": split_choices(ask_text("Field(s) of study, comma-separated: ")),
        "region": ask_text("Country or region: "),
        "income": ask_number("Annual household income: ", 0),
        "marks": ask_number("Marks or grade percentage (0-100): ", 0, 100),
    }
    return profile


def choice_matches(options, choices):
    """Return True when options allow any value or overlap with choices."""
    if any(option.casefold() == "any" for option in options):
        return True
    normalized_options = {option.casefold() for option in options}
    return any(choice.casefold() in normalized_options for choice in choices)


def is_eligible(scholarship, profile):
    """Check a student's details against a scholarship's listed criteria."""
    levels = scholarship.get("levels", ["Any"])
    fields = scholarship.get("fields", ["Any"])
    regions = scholarship.get("regions", ["Any"])
    max_income = scholarship.get("max_income")
    min_marks = scholarship.get("min_marks", 0)

    return (
        choice_matches(levels, [profile["level"]])
        and choice_matches(fields, profile["fields"])
        and choice_matches(regions, [profile["region"]])
        and (max_income is None or profile["income"] <= max_income)
        and profile["marks"] >= min_marks
    )


def display_scholarship(scholarship, number=None):
    """Print one scholarship in a readable format."""
    heading = scholarship.get("name", "Untitled scholarship")
    if number is not None:
        heading = "{}. {}".format(number, heading)
    print("\n" + heading)
    print("   Sponsor: {}".format(scholarship.get("sponsor", "Not listed")))
    print("   Study levels: {}".format(", ".join(scholarship.get("levels", ["Any"]))))
    print("   Fields: {}".format(", ".join(scholarship.get("fields", ["Any"]))))
    print("   Regions: {}".format(", ".join(scholarship.get("regions", ["Any"]))))

    max_income = scholarship.get("max_income")
    if max_income is None:
        print("   Income limit: None listed")
    else:
        print("   Maximum annual household income: {}".format(max_income))

    print("   Minimum marks: {}".format(scholarship.get("min_marks", 0)))
    print("   Deadline: {}".format(scholarship.get("deadline") or "Not listed"))
    print("   Official source: {}".format(scholarship.get("url") or "Not added"))


def display_list(scholarships):
    if not scholarships:
        print("\nNo scholarships found.")
        return

    print("\nFound {} scholarship(s):".format(len(scholarships)))
    for number, scholarship in enumerate(scholarships, start=1):
        display_scholarship(scholarship, number)


def find_matches(scholarships):
    profile = ask_profile()
    matches = [
        scholarship
        for scholarship in scholarships
        if is_eligible(scholarship, profile)
    ]
    print("\nResults for {}:".format(profile["name"]))
    display_list(matches)


def search_scholarships(scholarships):
    query = ask_text("\nSearch by name, sponsor, field, level, or region: ").casefold()
    matches = []
    for scholarship in scholarships:
        searchable_text = " ".join(
            [
                scholarship.get("name", ""),
                scholarship.get("sponsor", ""),
                " ".join(scholarship.get("fields", [])),
                " ".join(scholarship.get("levels", [])),
                " ".join(scholarship.get("regions", [])),
            ]
        )
        if query in searchable_text.casefold():
            matches.append(scholarship)
    display_list(matches)


def add_scholarship(scholarships):
    """Add a scholarship and save the updated list."""
    print("\nAdd a scholarship (enter 'Any' for an unrestricted category).")
    max_income_text = input(
        "Maximum annual household income, or leave blank for no limit: "
    ).strip()
    if max_income_text:
        try:
            max_income = float(max_income_text)
            if max_income < 0:
                raise ValueError
        except ValueError:
            print("Income limit must be a non-negative number.")
            return
    else:
        max_income = None

    min_marks_text = input("Minimum marks (0-100, blank for 0): ").strip()
    if min_marks_text:
        try:
            min_marks = float(min_marks_text)
            if not 0 <= min_marks <= 100:
                raise ValueError
        except ValueError:
            print("Minimum marks must be a number from 0 to 100.")
            return
    else:
        min_marks = 0

    scholarship = {
        "name": ask_text("Scholarship name: "),
        "sponsor": ask_text("Sponsor: "),
        "levels": split_choices(ask_text("Study levels, comma-separated: ")),
        "fields": split_choices(ask_text("Fields, comma-separated: ")),
        "regions": split_choices(ask_text("Countries or regions, comma-separated: ")),
        "max_income": max_income,
        "min_marks": min_marks,
        "deadline": input("Deadline (optional): ").strip(),
        "url": input("Official source URL (optional): ").strip(),
    }

    scholarships.append(scholarship)
    try:
        save_scholarships(scholarships)
    except OSError as error:
        scholarships.pop()
        print("Could not save the scholarship: {}".format(error))
        return

    print("Scholarship added and saved in scholarships.json.")


def main():
    print("=" * 48)
    print("             SCHOLARCONNECT")
    print("          Scholarship Finder")
    print("=" * 48)
    print("The included records are fictional demo data, not real offers.")

    try:
        scholarships = load_scholarships()
    except ValueError as error:
        print("\n{}".format(error))
        return

    while True:
        print("\nMenu")
        print("1. Find scholarships for me")
        print("2. Browse all scholarships")
        print("3. Search scholarships")
        print("4. Add a scholarship")
        print("5. Exit")
        choice = input("Choose 1-5: ").strip()

        if choice == "1":
            find_matches(scholarships)
        elif choice == "2":
            display_list(scholarships)
        elif choice == "3":
            search_scholarships(scholarships)
        elif choice == "4":
            add_scholarship(scholarships)
        elif choice == "5":
            print("Thank you for using ScholarConnect. Goodbye!")
            break
        else:
            print("Please choose a number from 1 to 5.")


if __name__ == "__main__":
    main()
