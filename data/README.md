# Registration data

The UK Department for Transport publishes [vehicle licensing statistics data files](https://www.gov.uk/government/statistical-data-sets/vehicle-licensing-statistics-data-files) from Driver and Vehicle Licensing Agency records. This analysis uses **df_VEH0160_UK** and the body type **Cars**. See the [department’s background notes](https://www.gov.uk/government/publications/vehicles-statistics-information/vehicle-licensing-statistics-notes-and-definitions) for coverage.

[Download the exact Q2 2026 CSV release](https://assets.publishing.service.gov.uk/media/6aad4b1ef1f8d2a39605fa1b/df_VEH0160_UK.csv). Save the unedited file in this folder as `df_VEH0160_UK.csv`. The analysis uses the first six quarter columns, from Q1 2025 to Q2 2026, selected by name. The release also contains earlier quarters and other vehicle categories.

| File identity | Value |
|---|---|
| Source release | UK file through 2026 Q2, listed 23 September 2026 |
| Download size | 10,324,466 bytes |
| SHA-256 of the published CSV used for the rebuild | `204fb505266ddc565b3585260ed7bc4f231958ae71fb9422015ea55a085a87a5` |

The preparation script checks the hash before writing any data. A later release or an Excel resave can change the bytes. Keep the original CSV intact. The public repository includes summary tables. The source and optional full SQL export stay local.

Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). The attribution applies to the source information. The project is independent of the publisher and Mercedes-Benz AG.

[Reproduction guide](../documentation/Methodology.md)
