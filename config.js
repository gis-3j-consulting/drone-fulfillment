// 3J Drone Fulfillment Center: settings
// Edit this file only. index.html reads it on load.

window.APP_CONFIG = {
  // ---- AGOL tables ----
  // REST URL of each hosted table. "/0" at the end is the table number inside the service.
  // Leave ordersUrl empty ("") to run in DEMO MODE: orders and stock are kept in this browser only.
  ordersUrl:    "https://services3.arcgis.com/pZZTDhBBLO3B9dnl/arcgis/rest/services/orders/FeatureServer/0",
  inventoryUrl: "https://services3.arcgis.com/pZZTDhBBLO3B9dnl/arcgis/rest/services/DFC_inventory/FeatureServer/0",

  // ---- Sign-in (tables shared with the organization) ----
  // Client ID from your OAuth 2.0 developer credentials item in AGOL.
  // With a clientId set, the app shows "Sign in with ArcGIS" and uses the signed-in user's access.
  clientId: "oW8IoTXUWikxnM6J",
  portalUrl: "https://www.arcgis.com",   // or your org URL, e.g. "https://3jconsulting.maps.arcgis.com"

  // Alternative to sign-in: a scoped API key. Leave empty when using clientId.
  apiKey: "",

  // ---- App settings ----
  // PIN for the pilot board at /#dispatch
  dispatchPin: "1225",

  // How often the app checks AGOL for changes, in seconds
  pollSeconds: 8,

  // Show "Only N left!" on the kiosk when stock is at or below this number (0 turns it off)
  lowStockAt: 3,

  // Suggestions shown under "Landing zone" (people can still type their own)
  landingZones: [
    "Front desk",
    "Big conference room",
    "Kitchen",
    "Planning pod",
    "Engineering pod",
    "GIS corner",
    "Marketing pod"
  ]
};
