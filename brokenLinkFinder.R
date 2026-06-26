library(curl)
library(furrr)
library(dplyr)
library(tibble)

urls <- readLines("../../../../avilist/biblio.txt")

check_url <- function(url) {
  h <- new_handle(
    nobody = TRUE,
    followlocation = TRUE,
    useragent = "Mozilla/5.0"
  )
  
  tryCatch(
    curl_fetch_memory(url, handle = h)$status_code,
    error = function(e) NA_integer_
  )
}

plan(multisession, workers = 24)

results <- tibble(
  url = urls,
  status = future_map_int(
    urls,
    check_url,
    .progress = TRUE
  )
)

write.csv(results, "biblio_status.csv", row.names = FALSE)