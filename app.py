import streamlit as st
import csv
import os
from datetime import datetime

# ==========================================
# PAGE CONFIGURATION & CLASSIC STYLING
# ==========================================
st.set_page_config(
    page_title="Barnyard Inventory",
    page_icon="🚜",
    layout="wide"
)

# Custom Classic Workshop CSS
st.markdown("""
<style>
    .main-header {
        font-family: 'Georgia', serif;
        font-weight: bold;
        color: #2C3E50;
        border-bottom: 2px solid #2C3E50;
        padding-bottom: 10px;
        margin-bottom: 20px;
    }
    .stButton>button {
        border-radius: 4px;
    }
    .metric-card {
        background-color: #F8F9FA;
        border: 1px solid #DEE2E6;
        border-radius: 6px;
        padding: 12px;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

CSV_FILE = "barnyard_inventory.csv"
FIELDNAMES = [
    "Item ID", "Item Name", "Category", "Sub-Type", "Size/Spec",
    "Quantity", "Location Category", "Location Detail",
    "Date Created", "Last Edited"
]

DEFAULT_CATEGORIES = [
    "Plumbing", "Carpentry", "Paint", "Automotive",
    "Bolts/Screws", "Nuts", "Tools", "Miscellaneous"
]


# ==========================================
# HELPER FUNCTIONS
# ==========================================
def load_inventory():
    inventory = []
    if os.path.exists(CSV_FILE):
        with open(CSV_FILE, mode="r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                try:
                    row["Quantity"] = int(row.get("Quantity", 1))
                except ValueError:
                    row["Quantity"] = 1
                inventory.append(row)
    return inventory


def save_inventory(inventory):
    with open(CSV_FILE, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(inventory)


# Initialize Session State
if "inventory" not in st.session_state:
    st.session_state.inventory = load_inventory()

if "custom_categories" not in st.session_state:
    st.session_state.custom_categories = []

# Synchronize categories from state and saved data
existing_csv_cats = list(set([item.get("Category", "") for item in st.session_state.inventory if item.get("Category")]))
all_categories = sorted(list(set(DEFAULT_CATEGORIES + st.session_state.custom_categories + existing_csv_cats)))

# ==========================================
# SIDEBAR NAVIGATION & CATEGORY MANAGEMENT
# ==========================================
st.sidebar.title("🚜 Barnyard Control")
menu = st.sidebar.radio("Navigation", ["🔍 Browse & Search", "📥 Add New Item", "🏷️ Manage Categories"])

st.sidebar.divider()

# Category Filter for Quick Browsing
category_filter = st.sidebar.selectbox(
    "Filter View by Category",
    ["All Categories"] + all_categories
)

st.sidebar.divider()

# ==========================================
# CATEGORY MANAGEMENT SECTION
# ==========================================
if menu == "🏷️ Manage Categories":
    st.markdown("<h2 class='main-header'>🏷️ Category Management</h2>", unsafe_allow_html=True)
    st.info("Add new categories, rename existing ones, or remove unused categories.")

    col1, col2, col3 = st.columns(3)

    # 1. Add Category
    with col1:
        st.subheader("Add Category")
        new_cat_name = st.text_input("New Category Name", key="new_cat_input").strip().capitalize()
        if st.button("➕ Add Category", use_container_width=True):
            if new_cat_name and new_cat_name not in all_categories:
                st.session_state.custom_categories.append(new_cat_name)
                st.success(f"Added category: **{new_cat_name}**")
                st.rerun()
            elif new_cat_name in all_categories:
                st.warning("Category already exists.")
            else:
                st.error("Please enter a category name.")

    # 2. Rename Category
    with col2:
        st.subheader("Rename Category")
        target_cat = st.selectbox("Select Category to Rename", all_categories, key="rename_select")
        renamed_cat = st.text_input("New Name", key="rename_input").strip().capitalize()
        if st.button("✏️ Update Category", use_container_width=True):
            if renamed_cat and target_cat:
                # Update items in inventory
                updated_count = 0
                for item in st.session_state.inventory:
                    if item.get("Category") == target_cat:
                        item["Category"] = renamed_cat
                        item["Last Edited"] = datetime.now().strftime("%Y-%m-%d %H:%M")
                        updated_count += 1

                save_inventory(st.session_state.inventory)

                # Update custom categories list
                if target_cat in st.session_state.custom_categories:
                    st.session_state.custom_categories.remove(target_cat)
                st.session_state.custom_categories.append(renamed_cat)

                st.success(f"Renamed **{target_cat}** to **{renamed_cat}** ({updated_count} items updated).")
                st.rerun()

    # 3. Delete Category
    with col3:
        st.subheader("Delete Category")
        del_cat = st.selectbox("Select Category to Delete", all_categories, key="del_select")
        if st.button("🗑️ Delete Category", use_container_width=True):
            items_using = [i for i in st.session_state.inventory if i.get("Category") == del_cat]
            if items_using:
                st.error(f"Cannot delete: {len(items_using)} item(s) are using this category. Reassign them first.")
            else:
                if del_cat in st.session_state.custom_categories:
                    st.session_state.custom_categories.remove(del_cat)
                st.success(f"Deleted category: **{del_cat}**")
                st.rerun()

# ==========================================
# 1. INPUT SECTION
# ==========================================
elif menu == "📥 Add New Item":
    st.markdown("<h2 class='main-header'>📥 Input New Inventory Item</h2>", unsafe_allow_html=True)

    with st.form("input_form", clear_on_submit=False):
        col1, col2 = st.columns(2)

        with col1:
            item_name = st.text_input("Item Name / Title", placeholder="e.g., Hex Cap Screw, Flange Nut, Pipe Wrench")
            quantity = st.number_input("Amount / Quantity", min_value=1, value=1, step=1)
            category = st.selectbox("Select Category", all_categories)

        with col2:
            subtype = "N/A"
            size_spec = "N/A"

            if category in ["Bolts/Screws", "Nuts"]:
                st.markdown("### 🔩 Fastener Specifications")
                system_type = st.radio("Measurement System", ["Metric", "Standard (Imperial)"], horizontal=True)

                if category == "Bolts/Screws":
                    fastener_kind = st.selectbox("Fastener Type",
                                                 ["Bolt", "Machine Screw", "Wood Screw", "Self-Tapping Screw",
                                                  "Lag Bolt", "Other"])
                    subtype = f"{system_type} - {fastener_kind}"

                    # DYNAMIC FORMAT GUIDANCE & PLACEHOLDERS FOR BOLTS/SCREWS
                    if system_type == "Metric":
                        st.caption("Format Guide: **[Diameter] x [Pitch] x [Length]**")
                        size_spec = st.text_input("Enter Size", placeholder="e.g., M8 x 1.25 x 30mm")
                    else:
                        st.caption("Format Guide: **[Diameter] - [Threads Per Inch] x [Length]**")
                        size_spec = st.text_input("Enter Size", placeholder="e.g., 1/4\"-20 x 1.5\" or #10-24 x 1\"")

                elif category == "Nuts":
                    nut_kind = st.selectbox("Nut Type",
                                            ["Hex Nut", "Lock Nut (Nyloc)", "Wing Nut", "Flange Nut", "Cap Nut",
                                             "Other"])
                    subtype = f"{system_type} - {nut_kind}"

                    # DYNAMIC FORMAT GUIDANCE & PLACEHOLDERS FOR NUTS
                    if system_type == "Metric":
                        st.caption("Format Guide: **[Diameter] x [Pitch]**")
                        size_spec = st.text_input("Enter Size", placeholder="e.g., M8 x 1.25 or M6 x 1.0")
                    else:
                        st.caption("Format Guide: **[Diameter] - [Threads Per Inch]**")
                        size_spec = st.text_input("Enter Size", placeholder="e.g., 3/8\"-16 or 1/4\"-20")

            else:
                size_spec = st.text_input("Size / Specification (Optional)",
                                          placeholder="e.g., 1/2 in, 10mm, 25ft").strip()
                if not size_spec:
                    size_spec = "N/A"

        st.divider()
        st.markdown("### 📍 Storage Location")

        loc_col1, loc_col2 = st.columns(2)
        with loc_col1:
            loc_category = st.selectbox("Location Category", [
                "Custom Bank/Bay",
                "Shelf Number",
                "Locker Number",
                "Floor Area Region (A-D)"
            ])

        with loc_col2:
            if loc_category == "Custom Bank/Bay":
                loc_detail = st.text_input("Enter Bank / Bay Name", placeholder="e.g., North Wall Bay 2")
            elif loc_category == "Shelf Number":
                loc_detail = st.selectbox("Select Shelf", [f"Shelf {i}" for i in range(1, 11)])
            elif loc_category == "Locker Number":
                loc_detail = st.selectbox("Select Locker", [f"Locker {i}" for i in range(1, 11)])
            else:
                loc_detail = st.radio("Select Floor Region", ["Region A", "Region B", "Region C", "Region D"],
                                      horizontal=True)

        submitted = st.form_submit_button("Submit Item to Inventory", use_container_width=True)

    if submitted:
        clean_name = item_name.strip()
        clean_size = size_spec.strip()

        if not clean_name:
            st.error("Please enter an Item Title.")
        elif category in ["Bolts/Screws", "Nuts"] and not clean_size:
            st.error(f"Please enter the size specification for the {category[:-1].lower()}.")
        else:
            # Duplicate check
            existing_item = None
            existing_idx = None
            for idx, item in enumerate(st.session_state.inventory):
                if (item["Item Name"].lower() == clean_name.lower() and
                        item.get("Category", "").lower() == category.lower() and
                        item.get("Size/Spec", "").lower() == clean_size.lower()):
                    existing_item = item
                    existing_idx = idx
                    break

            if existing_item:
                st.warning(f"⚠️ An item named **'{clean_name}'** ({clean_size}) already exists under **{category}**!")

                col_add, col_new = st.columns(2)
                with col_add:
                    if st.button("➕ Add Amount to Existing Inventory", use_container_width=True):
                        st.session_state.inventory[existing_idx]["Quantity"] += int(quantity)
                        st.session_state.inventory[existing_idx]["Last Edited"] = datetime.now().strftime(
                            "%Y-%m-%d %H:%M")
                        save_inventory(st.session_state.inventory)
                        st.success(
                            f"Added {quantity} to existing '{clean_name}'. New total: {st.session_state.inventory[existing_idx]['Quantity']}")
                        st.rerun()

                with col_new:
                    if st.button("📝 Create as Separate Item Entry", use_container_width=True):
                        new_id = f"ITEM-{1000 + len(st.session_state.inventory) + 1}"
                        now = datetime.now().strftime("%Y-%m-%d %H:%M")
                        new_row = {
                            "Item ID": new_id, "Item Name": clean_name, "Category": category,
                            "Sub-Type": subtype, "Size/Spec": clean_size, "Quantity": int(quantity),
                            "Location Category": loc_category, "Location Detail": loc_detail,
                            "Date Created": now, "Last Edited": now
                        }
                        st.session_state.inventory.append(new_row)
                        save_inventory(st.session_state.inventory)
                        st.success(f"Saved separate entry '{clean_name}' (ID: {new_id}).")
                        st.rerun()
            else:
                new_id = f"ITEM-{1000 + len(st.session_state.inventory) + 1}"
                now = datetime.now().strftime("%Y-%m-%d %H:%M")
                new_row = {
                    "Item ID": new_id, "Item Name": clean_name, "Category": category,
                    "Sub-Type": subtype, "Size/Spec": clean_size, "Quantity": int(quantity),
                    "Location Category": loc_category, "Location Detail": loc_detail,
                    "Date Created": now, "Last Edited": now
                }
                st.session_state.inventory.append(new_row)
                save_inventory(st.session_state.inventory)
                st.success(
                    f"Successfully saved '{clean_name}' ({clean_size}) to {loc_detail} under category [{category}]!")
                st.rerun()

# ==========================================
# 2. BROWSE & SEARCH SECTION
# ==========================================
elif menu == "🔍 Browse & Search":
    st.markdown("<h2 class='main-header'>🔍 Workshop Inventory Overview</h2>", unsafe_allow_html=True)

    # Top Summary Metrics
    m1, m2, m3 = st.columns(3)
    total_items = len(st.session_state.inventory)
    total_units = sum([item["Quantity"] for item in st.session_state.inventory])
    low_stock = sum([1 for item in st.session_state.inventory if item["Quantity"] <= 2])

    m1.metric("Unique Inventory Items", total_items)
    m2.metric("Total Stock Count", total_units)
    m3.metric("Low Stock Items (≤2)", low_stock)

    st.divider()

    search_query = st.text_input(" Search items by name, specification, location, or ID...",
                                 placeholder="e.g., M8, Wrench, Shelf 2").strip().lower()

    # Filter items matching search term AND sidebar category filter
    items_to_show = []
    for idx, item in enumerate(st.session_state.inventory):
        item_cat = item.get("Category", "Uncategorized")
        cat_match = (category_filter == "All Categories") or (item_cat.lower() == category_filter.lower())

        search_match = not search_query or (
                search_query in item["Item Name"].lower() or
                search_query in item.get("Size/Spec", "").lower() or
                search_query in item.get("Location Detail", "").lower() or
                search_query in item["Item ID"].lower()
        )

        if cat_match and search_match:
            items_to_show.append((idx, item))

    if category_filter != "All Categories":
        st.info(f"Showing items in Category: **{category_filter}** ({len(items_to_show)} entries)")

    if not items_to_show:
        st.warning("No matching items found in the barnyard inventory.")
    else:
        for idx, item in items_to_show:
            card_title = f"📦 {item['Item Name']} [{item.get('Category', 'General')}]"
            card_subtitle = f"Qty: {item['Quantity']} | Location: {item['Location Detail']}"

            if item.get("Size/Spec") and item.get("Size/Spec") != "N/A":
                card_subtitle += f" | Size: {item['Size/Spec']}"

            with st.expander(f"{card_title} — {card_subtitle}"):
                col_a, col_b = st.columns(2)

                with col_a:
                    st.markdown(f"**Item ID:** `{item['Item ID']}`")
                    st.markdown(f"**Category:** `{item.get('Category', 'Uncategorized')}`")
                    if item.get("Sub-Type") and item.get("Sub-Type") != "N/A":
                        st.markdown(f"**Sub-Type:** {item['Sub-Type']}")
                    if item.get("Size/Spec") and item.get("Size/Spec") != "N/A":
                        st.markdown(f"**Size / Specification:** `{item['Size/Spec']}`")

                with col_b:
                    st.markdown(f"**Location Category:** {item['Location Category']}")
                    st.markdown(f"**Specific Location:** {item['Location Detail']}")
                    st.markdown(f"**Date Created:** {item['Date Created']}")
                    st.markdown(f"**Last Edited:** {item['Last Edited']}")

                st.divider()

                # Quick Stock Management Controls
                st.markdown("#### ⚡ Dynamic Quick-Edit Controls")
                c1, c2, c3 = st.columns([2, 2, 1])

                with c1:
                    new_qty = st.number_input("Adjust Quantity Direct", min_value=0, value=item["Quantity"],
                                              key=f"qty_input_{idx}")
                    if new_qty != item["Quantity"]:
                        if st.button("💾 Save Quantity", key=f"save_qty_{idx}"):
                            st.session_state.inventory[idx]["Quantity"] = new_qty
                            st.session_state.inventory[idx]["Last Edited"] = datetime.now().strftime("%Y-%m-%d %H:%M")
                            save_inventory(st.session_state.inventory)
                            st.success("Quantity updated!")
                            st.rerun()

                with c2:
                    new_loc = st.text_input("Update Location", value=item["Location Detail"], key=f"loc_input_{idx}")
                    if new_loc != item["Location Detail"]:
                        if st.button("📍 Save Location", key=f"save_loc_{idx}"):
                            st.session_state.inventory[idx]["Location Detail"] = new_loc
                            st.session_state.inventory[idx]["Last Edited"] = datetime.now().strftime("%Y-%m-%d %H:%M")
                            save_inventory(st.session_state.inventory)
                            st.success("Location updated!")
                            st.rerun()

                with c3:
                    st.markdown("<br>", unsafe_allow_html=True)
                    if st.button("🗑️ Delete Item", key=f"del_{idx}", use_container_width=True):
                        st.session_state.inventory.pop(idx)
                        save_inventory(st.session_state.inventory)
                        st.success("Item deleted!")
                        st.rerun()