terraform{
    required_providers{
        google = {
            source = "hashicorp/google"
            version = "5.18.0"
        }
    }
}

# 1. The Provider: Telling Terraform how to log into your Google Cloud
provider "google"{
    credentials = file("/mnt/c/Users/asus/Downloads/de-zoomcamp-2-485306-411039b80e8f.json")
    project = "de-zoomcamp-2-485306"
    region = "us-central1"
}

# 2. The Data Lake: Creating a Cloud Storage Bucket
resource "google_storage_bucket" "taxi_data_lake"{
    name = "bruin_taxi_bucket_7"
    location = "US"
    force_destroy = true

    lifecycle_rule{
        condition{
            age = 1
        }
        action{
            type = "AbortIncompleteMultipartUpload"
        }
    }
}

# 3. The Data Warehouse: Creating a BigQuery Dataset
resource "google_bigquery_dataset" "taxi_datawarehouse"{
    dataset_id = "bruin_taxi_prod_warehouse"
    location = "US"
    delete_contents_on_destroy = true
}

resource "google_bigquery_dataset" "staging_area"{
    dataset_id = "staging"
    location = "US"
    delete_contents_on_destroy = true  
}

resource "google_bigquery_dataset" "reports_area"{
    dataset_id = "reports"
    location = "US"
    delete_contents_on_destroy = true
}

