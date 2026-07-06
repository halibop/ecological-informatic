
// 1. Load park boundary Shapefile data
var parks = ee.FeatureCollection("projects/ee-yuqingxue82/assets/gy3"); // Use your asset path
print(parks, "Parks");

// Focus the map view on the park boundary
Map.centerObject(parks, 10);
Map.addLayer(parks, {}, "Parks");

// 2. Create buffer ranges (30m to 1200m, with a 30m interval)
var bufferDistances = ee.List.sequence(30, 1200, 30); // From 30m to 1200m with 30m intervals

// 3. Load Landsat 8 land surface temperature data (2022 and 2023)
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

// 4. Calculate the average LST and area for each buffer
var results = parks.map(function(park) {
  var parkID = park.get("ID"); // Get the park ID

  // Initialize the buffer results collection
  var bufferResults = ee.FeatureCollection([]);

  // Calculate the first buffer (30m)
  var buffer1 = park.geometry().buffer(30); // 30m buffer
  var ring1 = buffer1.difference(park.geometry()); // Ring area from the park boundary to 30m
  var buffer1LST = meanImage.select("LST").reduceRegion({
    reducer: ee.Reducer.mean(),
    geometry: ring1,
    scale: 30,
    maxPixels: 1e13
  }).get("LST");
  var buffer1Area = ring1.area();

  // Create the buffer 1 feature
  var buffer1Feature = ee.Feature(null, {
    "park_id": parkID,
    "buffer_distance": 30,
    "mean_temperature": buffer1LST,
    "area_m2": buffer1Area
  });

  // Add buffer 1 to the results collection
  bufferResults = bufferResults.merge(ee.FeatureCollection([buffer1Feature]));

  // Calculate the remaining buffer rings (starting from buffer 2)
  var otherBuffers = bufferDistances.slice(1).map(function(currentDist) {
    currentDist = ee.Number(currentDist);

    // Current buffer
    var currentBuffer = park.geometry().buffer(currentDist);

    // Previous buffer
    var prevDist = currentDist.subtract(30); // Previous buffer distance
    var previousBuffer = park.geometry().buffer(prevDist);

    // Current buffer ring
    var ring = currentBuffer.difference(previousBuffer);

    // Calculate the average LST for the current buffer ring
    var bufferLST = meanImage.select("LST").reduceRegion({
      reducer: ee.Reducer.mean(),
      geometry: ring,
      scale: 30,
      maxPixels: 1e13
    }).get("LST");

    // Calculate the area of the current buffer ring (in square meters)
    var bufferArea = ring.area();

    // Return the buffer ring result
    return ee.Feature(null, {
      "park_id": parkID,
      "buffer_distance": currentDist,
      "mean_temperature": bufferLST,
      "area_m2": bufferArea
    });
  });

  // Merge the remaining buffer ring results into the results collection
  bufferResults = bufferResults.merge(ee.FeatureCollection(otherBuffers));

  return bufferResults;
}).flatten(); // Flatten all park buffer results into one collection

// Check the results
print(results, "Results");

// 5. Export the buffer LST and area results
Export.table.toDrive({
  collection: results,
  description: "Park_Buffer_Ring_Temperature_Landsat_2022_2023",
  fileFormat: "CSV"
});

// 6. Export the dates of the Landsat images used
var dateResults = ee.FeatureCollection(landsatDates.map(function(date) {
  return ee.Feature(null, {"date": date});
}));

Export.table.toDrive({
  collection: dateResults,
  description: "Landsat_Dates_Used",
  fileFormat: "CSV"
});
