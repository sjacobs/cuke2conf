# cuke2conf

cuke2conf turns Cucumber JSON test results into formatted Confluence pages. It summarises features and scenarios, including step results and attachments, so your BDD insights live where your team collaborates.

## Get it

- **Python package:** `pip install cuke2confluence[publish]`
- **Docker image:** `docker pull sjacobs/cuke2confluence:latest`

## How to use
Provide your Cucumber report in JSON format and a title to generate Confluence storage XML:

    cuke2conf --json /path/to/cucumber.json --title "My Test Report" --out page-storage.xml

Paste the contents of `page-storage.xml` into a Confluence page using the source editor or REST API. Alternatively, publish directly to Confluence by providing your Confluence site URL, user and API token, along with the space key and optional parent page ID:

    cuke2conf --json /path/to/cucumber.json --title "My Test Report" --space QA --parent 123456 --publish

If you prefer to use Docker:

    docker run -v "$PWD:/work/" lukian/cuke2confluence:latest --json target/cucumber-report/cucumber.json --title "My Test Result"
