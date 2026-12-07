
# 3J Drone Fulfillment Center web links
Kiosk/order sheet - https://gis-3j-consulting.github.io/drone-fulfillment/
Stockroom/Backroom - https://gis-3j-consulting.github.io/drone-fulfillment/#dispatch
Drone Flight Tracker - https://gis-3j-consulting.github.io/drone-fulfillment/tracker.html
Storm Front Tracker - https://gis-3j-consulting.github.io/drone-fulfillment/weather.html

# 3J Drone Fulfillment Center

Holiday kiosk for an iPad. People pick one goodie, enter a name and landing zone, and a "drone" delivers it. Pilots decide whether each order gets the real item or a lump of coal.

| File | What it is |
|---|---|
| `index.html` | The whole app: sign-in, kiosk, pilot board, stockroom |
| `config.js` | Settings: table URLs, sign-in client ID, PIN, poll interval, low-stock warning, landing zones |
| `setup_orders_layer.py` | Optional: builds the AGOL tables for you (skip if you built them by hand) |

Pages:
- `/` kiosk
- `/#dispatch` pilot board + stockroom (PIN from `config.js`, default `1225`)

## AGOL tables

Field names must match exactly (lowercase).

**orders** (`ordersUrl`)

| Field | Type | Values |
|---|---|---|
| code | String 12 | e.g. 3J-K7QM |
| requester | String 40 | |
| landing_zone | String 60 | |
| item_id | String 20 | car, santa, ornament, cookie, latte, scarf, beanie, snowball |
| items | String 100 | e.g. "1x Latte" |
| item_count | Short integer | 1 |
| note | String 80 | |
| status | String 20 | queued, packing, flight, delivered, cancelled |
| fulfillment | String 12 | pending, item, coal |
| coal_reason | String 80 | |
| drone | String 30 | pilot name |
| created_at | Date | |
| fulfilled_at | Date | |
| updated_at | Date | |

**inventory** (`inventoryUrl`, your DFC_inventory)

| Field | Type | Values |
|---|---|---|
| item_id | String 20 | car, santa, ornament, cookie, latte, scarf, beanie, snowball, coal |
| item_name | String 60 | display name |
| category | String 20 | gifts, treats, cozy, fun, coal |
| qty_start | Integer | starting count |
| qty_on_hand | Integer | current count |
| active | Short integer | 1 shown, 0 hidden |
| updated_at | Date | |

Items with no inventory row are treated as unlimited. If `inventoryUrl` is empty, everything is unlimited.

Both tables: editing enabled with Add, Update (Delete off).

## How it works

**Kiosk**
- `qty_on_hand = 0` puts a red SOLD OUT bar on the item, and it can't be picked.
- At or below `lowStockAt` the item shows "Only N left!". `active = 0` hides it.
- Placing an order saves `fulfillment = pending`. Stock is not taken yet.

**Pilot board**
- Order queue > Start packing
- Loading bay > **Launch item** (that item -1) or **Send coal instead** (coal -1). Coal reason is set to "Item sold out" or "Naughty list".
- In flight > Mark delivered
- **Back** from In flight and **Remove** put used stock back. Remove sets `status = cancelled`.
- **Stockroom**: +/- counts, Hide/Show items.

## Sign-in (tables shared with the organization)

With org-only sharing the app needs people to sign in with their AGOL account. One-time setup:

1. AGOL > Content > My content > **New item** > **Developer credentials** > **OAuth 2.0 credentials**. (Needs a Creator user type. If it asks about privileges or item access, skip; those aren't used for sign-in.)
2. **Redirect URLs**: add the exact page addresses the app runs at:
   - `http://127.0.0.1:5500/index.html` (Live Server)
   - `http://localhost:5500/index.html`
   - later your GitHub Pages address, e.g. `https://<user>.github.io/<repo>/`
3. Save, copy the **Client ID** into `config.js` as `clientId`.
4. If your org signs in through a custom URL or SSO, set `portalUrl` to `https://<yourorg>.maps.arcgis.com`.

What happens: the app shows "The depot is locked > Sign in with ArcGIS". After sign-in it returns to the app and stays signed in on that device for about two weeks. "Sign out" is in the kiosk footer.

Whoever signs in needs edit rights to the tables (a role that can edit features, and access to the items through org sharing).

The kiosk iPad: sign in once with an account that can edit, then hand it over. The person ordering just types their name.

## 1. Test on localhost

**Demo mode** (no AGOL): set `ordersUrl` to `""`. Orders and stock live in the browser; the ornament starts sold out.

**VS Code + Live Server**
1. Unzip, VS Code > File > Open Folder.
2. Extensions (Ctrl+Shift+X) > "Live Server" (Ritwick Dey) > Install.
3. Right-click `index.html` > Open with Live Server > `http://127.0.0.1:5500/index.html`.
4. Pilot board in a second tab: `http://127.0.0.1:5500/index.html#dispatch`, PIN 1225.

Use the exact address you registered as a redirect URL, otherwise AGOL rejects the sign-in.

**Without the extension**: `python -m http.server 5500` in the folder, open `http://localhost:5500/index.html`.

**iPad over Wi-Fi**: sign-in needs https or localhost, so the iPad can't sign in at `http://<pc-ip>:5500`. Test sign-in on the PC; use GitHub Pages (https) for the iPad.

**Troubleshooting**: F12 > Console. The red banner shows the AGOL error (wrong field name, no edit rights, wrong URL).

**Reset demo data**: F12 > Application > Local Storage > delete `3j-drone-demo-orders` and `3j-drone-demo-inventory`. Sign-in is stored as `3j-arcgis-session`.

## 2. Optional: build the tables with the script

`python setup_orders_layer.py` from the ArcGIS Pro Python Command Prompt. Creates service `3J_Drone_Orders` with both tables, seeds `STARTING_STOCK`, shares with the org, and prints the two URLs for `config.js`.

## 3. Publish with GitHub Pages

1. Repo with the three files > Settings > Pages > Deploy from branch `main` / root.
2. Add `https://<user>.github.io/<repo>/` (and `.../index.html`) as redirect URLs in the OAuth credentials.
3. On the iPad: open it, sign in, Share > Add to Home Screen.

Note: `config.js` is readable by anyone who opens the site. The client ID is fine to expose; it doesn't give access without a sign-in. The PIN is only a speed bump.
