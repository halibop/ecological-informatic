
# Install and load necessary packages
if (!require(openxlsx)) {
  install.packages("openxlsx")
}
library(openxlsx)

# Define function to calculate energy consumption
calculate_energy <- function(temperatures, areas, turning_points) {
  # Parameters
  k <- 1004.68
  p <- 1.2923
  f <- 1 / 3600000
  H <- 20

  # Initialize result vector
  energy_results <- numeric(nrow(turning_points))
  names(energy_results) <- turning_points$Park_Name

  # Loop through each park
  for (i in 1:nrow(turning_points)) {
    park_name <- turning_points$Park_Name[i]
    turning_index <- turning_points$Turning_Point_Index[i]

    # Print current park being processed
    cat(paste0("
Processing park: ", park_name, ", turning point index: ", turning_index, "
"))

    # If no turning point (index = -1), mark as NA and skip
    if (turning_index == -1) {
      energy_results[i] <- NA
      cat(paste0("Park ", park_name, " has no turning point, skipping calculation.
"))
      next
    }

    # Special case if turning index is 0
    if (turning_index == 0) {
      cat(paste0("Park ", park_name, " has turning point index 0, only includes data for the park itself.
"))

      # Extract temperature and area data for the park itself
      temp_row <- temperatures[temperatures$Park_Name == park_name, ]
      area_row <- areas[areas$Park_Name == park_name, ]

      # Check if park exists in temperature and area data frames
      if (nrow(temp_row) == 0) {
        warning(paste("Temperature data does not include park:", park_name))
        energy_results[i] <- NA
        next
      }
      if (nrow(area_row) == 0) {
        warning(paste("Area data does not include park:", park_name))
        energy_results[i] <- NA
        next
      }

      # Extract park's data
      temperature_array <- as.numeric(unlist(temp_row[ , 3:(3 + turning_index)]))
      area_array <- as.numeric(unlist(area_row[ , 3:(3 + turning_index)]))
      distances <- 0:turning_index  # Buffer zone numbered from 0 (park) to turning point

      # Print extracted data
      cat("Temperature array:
")
      print(temperature_array)
      cat("Area array:
")
      print(area_array)

      # Check for NA values
      if (any(is.na(temperature_array)) || any(is.na(area_array))) {
        warning(paste("Park", park_name, "data contains NA values."))
        energy_results[i] <- NA
        next
      }

      # Calculate cumulative s (only park data, so s = 0)
      s <- 0
      cat(paste0("Cumulative s: ", s, "
"))

      # Calculate total energy consumption
      energy <- k * p * f * H * s
      energy_results[i] <- energy
      cat(paste0("Park ", park_name, " energy consumption is ", round(energy, 4), " kWh
"))
      next
    }

    # Extract temperature and area data for current park
    temp_row <- temperatures[temperatures$Park_Name == park_name, ]
    area_row <- areas[areas$Park_Name == park_name, ]

    # Check if park exists in temperature and area data frames
    if (nrow(temp_row) == 0) {
      warning(paste("Temperature data does not include park:", park_name))
      energy_results[i] <- NA
      next
    }
    if (nrow(area_row) == 0) {
      warning(paste("Area data does not include park:", park_name))
      energy_results[i] <- NA
      next
    }

    # Confirm turning point index is within valid range
    # Temperature data starts from 3rd column
    max_index_temp <- ncol(temp_row) - 3
    max_index_area <- ncol(area_row) - 3
    max_index <- min(max_index_temp, max_index_area)

    if (turning_index > max_index) {
      warning(paste("Park", park_name, "turning point index out of range. Max index is", max_index, ", but actual index is", turning_index))
      energy_results[i] <- NA
      next
    }

    # Extract data from park to turning point
    temperature_array <- as.numeric(unlist(temp_row[ , 3:(3 + turning_index)]))
    area_array <- as.numeric(unlist(area_row[ , 3:(3 + turning_index)]))
    distances <- 0:turning_index  # Buffer zone numbered from 0 (park) to turning point

    # Print extracted data
    cat("Temperature array:
")
    print(temperature_array)
    cat("Area array:
")
    print(area_array)

    # Check for NA values
    if (any(is.na(temperature_array)) || any(is.na(area_array))) {
      warning(paste("Park", park_name, "data contains NA values."))
      energy_results[i] <- NA
      next
    }

    # Calculate cumulative s
    s <- 0
    for (j in 1:(length(distances) - 1)) {
      avg_area <- (area_array[j] + area_array[j + 1] + sqrt(area_array[j] * area_array[j + 1])) / 3
      temp_diff <- abs(temperature_array[j + 1] - temperature_array[j])
      s <- s + avg_area * temp_diff
    }
    cat(paste0("Cumulative s: ", s, "
"))

    # Calculate total energy consumption
    energy <- k * p * f * H * s
    energy_results[i] <- energy
    cat(paste0("Park ", park_name, " energy consumption is ", round(energy, 4), " kWh
"))
  }

  # Create result data frame
  energy_df <- data.frame(
    Park_Name = names(energy_results),
    Energy_Consumption_kWh = unlist(energy_results),
    stringsAsFactors = FALSE
  )

  return(energy_df)
}

# Ensure data frames are correctly formatted
# Convert temperature data from C to numeric
for (i in 3:ncol(C)) {  # Assuming temperature data starts from the 3rd column
  C[[i]] <- as.numeric(as.character(C[[i]]))
}

# Convert area data from S to numeric
for (i in 3:ncol(S)) {  # Assuming area data starts from the 3rd column
  S[[i]] <- as.numeric(as.character(S[[i]]))
}

# Ensure turning point index in L is numeric
L$Turning_Point_Index <- as.numeric(as.character(L$Turning_Point_Index))

# Check if data frames contain required columns
required_columns_C <- c("ID", "Park_Name", "Park_Temperature")
required_columns_S <- c("ID", "Park_Name", "Park_Area")
required_columns_L <- c("ID", "Park_Name", "Turning_Point_Index")

if (!all(required_columns_C %in% colnames(C))) {
  stop("Temperature data frame C is missing necessary columns.")
}
if (!all(required_columns_S %in% colnames(S))) {
  stop("Area data frame S is missing necessary columns.")
}
if (!all(required_columns_L %in% colnames(L))) {
  stop("Turning point index data frame L is missing necessary columns.")
}

# Check if park names are unique
if (any(duplicated(C$Park_Name))) {
  stop("There are duplicate park names in temperature data frame C. Please ensure each park name is unique.")
}
if (any(duplicated(S$Park_Name))) {
  stop("There are duplicate park names in area data frame S. Please ensure each park name is unique.")
}
if (any(duplicated(L$Park_Name))) {
  stop("There are duplicate park names in turning point index data frame L. Please ensure each park name is unique.")
}

# Check if parks in turning point data frame exist in temperature and area data frames
missing_in_C <- setdiff(L$Park_Name, C$Park_Name)
missing_in_S <- setdiff(L$Park_Name, S$Park_Name)

if (length(missing_in_C) > 0) {
  warning(paste("The following parks are missing from temperature data frame C:", paste(missing_in_C, collapse = ", ")))
}

if (length(missing_in_S) > 0) {
  warning(paste("The following parks are missing from area data frame S:", paste(missing_in_S, collapse = ", ")))
}

# Call function to calculate energy consumption
energy_results <- calculate_energy(C, S, L)

# View results
print(energy_results)

# Optionally: Save results to an Excel file
write.xlsx(energy_results, "Park_Energy_Consumption_Results.xlsx", rowNames = FALSE)
