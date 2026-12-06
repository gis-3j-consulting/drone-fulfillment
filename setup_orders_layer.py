"""
Set up ArcGIS Online for the 3J Drone Fulfillment Center.

Feature service "3J_Drone_Orders" with two tables:
  0  orders     one row per kiosk order, incl. what was actually sent (item or coal)
  1  inventory  one row per item plus coal, with the real stock count

Only needed if you want the script to build the tables. If you built them by hand
in AGOL, skip this and just make sure the field names match the README.

Safe to run more than once:
  - no service yet         -> creates it with both tables
  - service already exists -> adds any missing table or fields, keeps existing data
  - inventory table empty  -> fills it with STARTING_STOCK below

Capabilities: Create, Query, Update (no Delete).

Run from the ArcGIS Pro Python Command Prompt (or any env with the arcgis package):
    python setup_orders_layer.py
"""
import time
from arcgis.gis import GIS
from arcgis.features import FeatureLayerCollection

SERVICE_NAME = "3J_Drone_Orders"
SHARE_PUBLIC = False       # True = anyone can order without signing in; False = org sign-in (clientId in config.js)
GIS_URL = "pro"            # active ArcGIS Pro login, or "https://www.arcgis.com"
USERNAME = None            # set when GIS_URL is a URL; you will be prompted for the password

# How many of each you actually have. item_id must match the app.
STARTING_STOCK = [
    # item_id,   item_name,                     category, qty
    ("car",      "Fancy Car",                   "gifts",  2),
    ("santa",    "Big LEGO Santa",              "gifts",  1),
    ("ornament", "Hand-Carved Santa Ornament",  "gifts",  6),
    ("cookie",   "Sugar Cookie",                "treats", 24),
    ("latte",    "Latte",                       "treats", 20),
    ("scarf",    "Scarf",                       "cozy",   5),
    ("beanie",   "Beanie",                      "cozy",   5),
    ("snowball", "Snowball",                    "fun",    30),
    ("coal",     "Coal",                        "coal",   15),
]


def fld(name, ftype, alias, length=None, nullable=True):
    f = {"name": name, "type": ftype, "alias": alias, "nullable": nullable, "editable": True}
    if length:
        f["length"] = length
    return f


OID = {"name": "OBJECTID", "type": "esriFieldTypeOID", "alias": "OBJECTID", "nullable": False, "editable": False}
S, I, SI, D = "esriFieldTypeString", "esriFieldTypeInteger", "esriFieldTypeSmallInteger", "esriFieldTypeDate"

ORDER_FIELDS = [
    fld("code", S, "Order code", 12),
    fld("requester", S, "Requester", 40),
    fld("landing_zone", S, "Landing zone", 60),
    fld("item_id", S, "Item ID", 20),
    fld("items", S, "Items", 100),
    fld("item_count", SI, "Item count"),
    fld("note", S, "Note", 80),
    fld("status", S, "Status", 20),            # queued, packing, flight, delivered, cancelled
    fld("fulfillment", S, "Fulfillment", 12),  # pending, item, coal
    fld("coal_reason", S, "Coal reason", 80),
    fld("drone", S, "Drone", 30),
    fld("created_at", D, "Created"),
    fld("fulfilled_at", D, "Fulfilled"),
    fld("updated_at", D, "Updated"),
]
INVENTORY_FIELDS = [
    fld("item_id", S, "Item ID", 20),
    fld("item_name", S, "Item name", 60),
    fld("category", S, "Category", 20),
    fld("qty_start", I, "Starting quantity"),
    fld("qty_on_hand", I, "Quantity on hand"),
    fld("active", SI, "Active (1 shown, 0 hidden)"),
    fld("updated_at", D, "Updated"),
]


def table_def(tid, name, fields, display):
    return {"id": tid, "name": name, "type": "Table", "objectIdField": "OBJECTID",
            "displayField": display, "fields": [OID] + fields, "indexes": []}


def find_service(gis):
    me = gis.users.me.username
    for it in gis.content.search(f'title:"{SERVICE_NAME}" owner:{me}', item_type="Feature Service", max_items=20):
        if it.title == SERVICE_NAME:
            return it
    return None


def create_service(gis):
    if not gis.content.is_service_name_available(SERVICE_NAME, "featureService"):
        raise SystemExit(f"Service name {SERVICE_NAME} is taken by someone else's item. Change SERVICE_NAME.")
    item = gis.content.create_service(
        name=SERVICE_NAME,
        service_type="featureService",
        create_params={
            "name": SERVICE_NAME,
            "serviceDescription": "Orders and stock for the 3J Drone Fulfillment Center holiday kiosk",
            "hasStaticData": False,
            "maxRecordCount": 2000,
            "supportedQueryFormats": "JSON",
            "capabilities": "Create,Query,Update,Editing",
            "spatialReference": {"wkid": 102100},
        },
    )
    item.update(item_properties={"tags": "3J,holiday,drone",
                                 "snippet": "Orders and stock for the 3J Drone Fulfillment Center kiosk"})
    print(f"Created service {SERVICE_NAME}")
    return item


def ensure_table(item, name, fields, display, wanted_id):
    """Return the table's id, creating the table or adding missing fields as needed."""
    flc = FeatureLayerCollection.fromitem(item)   # fresh copy so new tables show up
    existing = {t.properties.name: t for t in flc.tables}
    if name not in existing:
        used = {t.properties.id for t in flc.tables} | {l.properties.id for l in flc.layers}
        tid = wanted_id if wanted_id not in used else max(used) + 1
        flc.manager.add_to_definition({"tables": [table_def(tid, name, fields, display)]})
        print(f"Added table '{name}' as /{tid}")
        return tid
    t = existing[name]
    have = {f["name"].lower() for f in t.properties.fields}
    missing = [f for f in fields if f["name"].lower() not in have]
    if missing:
        t.manager.add_to_definition({"fields": missing})
        print(f"Added fields to '{name}': {', '.join(f['name'] for f in missing)}")
    else:
        print(f"Table '{name}' already up to date (/{t.properties.id})")
    return t.properties.id


def main():
    gis = GIS(GIS_URL, USERNAME) if USERNAME else GIS(GIS_URL)
    print(f"Signed in as {gis.users.me.username}")

    item = find_service(gis) or create_service(gis)
    orders_id = ensure_table(item, "orders", ORDER_FIELDS, "code", 0)
    inv_id = ensure_table(item, "inventory", INVENTORY_FIELDS, "item_name", 1)
    FeatureLayerCollection.fromitem(item).manager.update_definition({"capabilities": "Create,Query,Update,Editing"})
    flc = FeatureLayerCollection.fromitem(item)

    tables = {t.properties.id: t for t in flc.tables}

    # Existing orders from before this upgrade: mark them pending so the board treats them normally
    orders = tables[orders_id]
    old = orders.query(where="fulfillment IS NULL", out_fields="OBJECTID", return_geometry=False)
    if old.features:
        now = int(time.time() * 1000)
        orders.edit_features(updates=[{"attributes": {"OBJECTID": f.attributes["OBJECTID"],
                                                      "fulfillment": "pending", "updated_at": now}}
                                      for f in old.features])
        print(f"Marked {len(old.features)} existing orders as fulfillment = pending")

    # Seed inventory once, and add rows for any item_id that is missing
    inv = tables[inv_id]
    have = {f.attributes["item_id"] for f in inv.query(where="1=1", out_fields="item_id", return_geometry=False).features}
    now = int(time.time() * 1000)
    adds = [{"attributes": {"item_id": i, "item_name": n, "category": c, "qty_start": q,
                            "qty_on_hand": q, "active": 1, "updated_at": now}}
            for i, n, c, q in STARTING_STOCK if i not in have]
    if adds:
        res = inv.edit_features(adds=adds)
        ok = sum(1 for r in res.get("addResults", []) if r.get("success"))
        print(f"Added {ok} inventory rows")
    else:
        print("Inventory already has every item. Counts left as they are.")

    level = "EVERYONE" if SHARE_PUBLIC else "ORGANIZATION"
    try:
        item.sharing.sharing_level = level            # arcgis 2.3+
    except AttributeError:
        item.share(everyone=SHARE_PUBLIC, org=True)   # older arcgis versions

    print("\nDone. Put these in config.js:\n")
    print(f'  ordersUrl:    "{item.url}/{orders_id}",')
    print(f'  inventoryUrl: "{item.url}/{inv_id}",\n')
    print(f"Item page: {gis.url}/home/item.html?id={item.id}")


if __name__ == "__main__":
    main()
