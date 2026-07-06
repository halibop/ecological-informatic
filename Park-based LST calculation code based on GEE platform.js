
// 1. Load park boundary Shapefile data
var parks = ee.FeatureCollection("projects/ee-yuqingxue82/assets/gy3"); // Use your asset path
print(parks, "Parks");

// Focus the map view on the park boundary
Map.centerObject(parks, 10);
Map.addLayer(parks, {}, "Parks");

// 2. Load Landsat 8 land surface temperature data (2022 and 2023)
var landsat2022 = ee.ImageCollection("LANDSAT/LC08/C02/T1_L2")
  .filterDate("2022-06-20", "2022-10-01")
  .filterBounds(parks)
  .map(function(image) {
    var lst = image.select("ST_B10")
      .multiply(0.00341802).add(149.0).subtract(273.15) // Convert to Celsius
      .rename("LST");
    return image.addBands(lst).set("date", image.date().format("YYYY-MM-dd"));
  });

var landsat2023 = ee.ImageCollection("LANDSAT/LC08/C02/T1_L2")
  .filterDate("2023-06-20", "2023-10-01")
  .filterBounds(parks)
  .map(function(image) {
    var lst = image.select("ST_B10")
      .multiply(0.00341802).add(149.0).subtract(273.15)
      .rename("LST");
    return image.addBands(lst).set("date", image.date().format("YYYY-MM-dd"));
  });

// Merge 2022 and 2023 data
var landsatCombined = landsat2022.merge(landsat2023);
print("Combined Landsat Collection Size: ", landsatCombined.size());

// Record the dates of the Landsat images used
var landsatDates = landsatCombined.aggregate_array("date");
print("Landsat Dates Used: ", landsatDates);

// Calculate the mean land surface temperature over the years
var meanImage = landsatCombined.mean();
Map.addLayer(meanImage.select("LST"), {min: 20, max: 50, palette: ["blue", "green", "red"]}, "Mean LST");

// 3. Calculate the average temperature and area for each park
var results = parks.map(function(park) {
  var parkID = park.get("ID"); // Get the park ID

  // Calculate the average LST inside the park
  var parkLST = meanImage.select("LST").reduceRegion({
    reducer: ee.Reducer.mean(),
    geometry: park.geometry(),
    scale: 30,
    maxPixels: 1e13
  }).get("LST");

  // Calculate the area of the park (in square meters)
  var parkArea = park.geometry().area();

  // Create a result feature
  return ee.Feature(null, {
    "park_id": parkID,
    "mean_temperature": parkLST,
    "area_m2": parkArea
  });
});

// Check the results
print(results, "Results");

// 4. Export the park internal temperature and area results
Export.table.toDrive({
  collection: results,
  description: "Park_Internal_Temperature_Area",
  fileFormat: "CSV"
});

// 5. Export the dates of the Landsat images used
var dateResults = ee.FeatureCollection(landsatDates.map(function(date) {
  return ee.Feature(null, {"date": date});
}));

Export.table.toDrive({
  collection: dateResults,
  description: "Landsat_Dates_Used",
  fileFormat: "CSV"
});
