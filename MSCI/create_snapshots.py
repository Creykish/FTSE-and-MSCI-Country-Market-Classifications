import yaml
import copy
import sys
from datetime import datetime


def group_changes(changes):
    grouped = {}
    for change in changes:
        key = change["date"]
        if key not in grouped:
            grouped[key] = []
        grouped[key].append(change)
    return grouped


def apply_change(changes, data: dict, forward=True):
    for change in changes:
        from_region = change["from"]
        to_region = change["to"]
        countries = change["countries"]

        if forward:
            region_added_to = next(
                (region for region in data["regions"] if region["name"] == to_region)
            )
            region_removed_from = next(
                (region for region in data["regions"] if region["name"] == from_region)
            )
        else:
            region_added_to = next(
                (region for region in data["regions"] if region["name"] == from_region)
            )
            region_removed_from = next(
                (region for region in data["regions"] if region["name"] == to_region)
            )

        region_added_to["countries"].extend(countries)
        region_removed_from["countries"] = [
            country
            for country in region_removed_from["countries"]
            if country not in countries
        ]
        region_added_to["countries"] = list(set(region_added_to["countries"]))
    return data


if __name__ == "__main__":

    file = sys.argv[1] if len(sys.argv) > 1 else "MSCI/regions.yaml"
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "MSCI/snapshots"

    with open(file, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    as_of = data["regions_as_of"]
    change_log = data["changelog"]

    forward_changes = [change for change in change_log if change["date"] > as_of]
    backward_changes = [change for change in change_log if change["date"] < as_of]


    # do backwards changes
    grouped_backward_changes = group_changes(backward_changes)
    # sort by date
    grouped_backward_changes = dict(
        sorted(grouped_backward_changes.items(), key=lambda x: x[0], reverse=True)
    )
    initial_data = copy.deepcopy(data)
    initial_data.pop("changelog")

    snapshots = []
    snapshots.append(copy.deepcopy(initial_data))

    for date, changes in grouped_backward_changes.items():
        next_change_date = next(
            (d for d in grouped_backward_changes.keys() if d < date), datetime.min.date()
        )
        new_data = copy.deepcopy(initial_data)
        apply_change(changes, new_data, forward=False)
        new_data["regions_as_of"] = next_change_date
        snapshots.append(new_data)
        initial_data = new_data

    # do forwards changes
    grouped_forward_changes = group_changes(forward_changes)
    # sort by date
    grouped_forward_changes = dict(
        sorted(grouped_forward_changes.items(), key=lambda x: x[0])
    )
    initial_data = copy.deepcopy(data)
    initial_data.pop("changelog")
    for date, changes in grouped_forward_changes.items():
        new_data = copy.deepcopy(initial_data)
        apply_change(changes, new_data, forward=True)
        new_data["regions_as_of"] = date
        snapshots.append(new_data)
        initial_data = new_data

    snapshots = sorted(snapshots, key=lambda x: x["regions_as_of"])

    # save snapshots to files
    for snapshot in snapshots:
        date = snapshot["regions_as_of"]
        with open(f"{output_dir}/regions {date}.yaml", "w") as f:
            yaml.dump(
                snapshot,
                f,
                default_flow_style=False,
                sort_keys=False,
                allow_unicode=True,
                width=1000,
            )
