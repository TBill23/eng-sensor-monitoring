# UML class diagram

```mermaid
classDiagram
    direction LR

    class Sensor {
        <<abstract>>
        -_sensor_id: str
        -_location: str
        -_delay_ms: int
        -_enabled: bool
        +sensor_type: str
        +sensor_id() str
        +location() str
        +delay_ms() int
        +enabled() bool
        +limits(thresholds)* tuple
        +is_alert(value, thresholds) bool
        +read(timeout_seconds) bool
    }
    class TemperatureSensor {
        +sensor_type = "temperature"
        +limits(thresholds) tuple
    }
    class HumiditySensor {
        +sensor_type = "humidity"
        +limits(thresholds) tuple
    }
    class EnergySensor {
        +sensor_type = "energy"
        +limits(thresholds) tuple
    }
    class Result {
        <<dataclass frozen>>
        +row: int
        +sensor_id: str
        +timestamp: str
        +value: str
        +status: str
        +reason: str
    }
    class loaders {
        <<module>>
        +load_sensors(path) dict, list
        +make_sensor(row, existing)
        +read_readings(path) generator
    }
    class processing {
        <<module>>
        +process_reading(reading, sensors, config) Result
        +parse_number(text)
        +is_iso_timestamp(text) bool
    }
    class collectors {
        <<module>>
        +collect_sequential(readings, sensors, config) list
        +collect_concurrent(readings, sensors, config) list
        +sort_results(results) list
    }
    class reports {
        <<module>>
        +summarize(results) dict
        +export_csv(results, path)
        +export_json(report, results, path)
    }

    Sensor <|-- TemperatureSensor
    Sensor <|-- HumiditySensor
    Sensor <|-- EnergySensor
    loaders "1" --> "0..*" Sensor : creates
    processing "1" --> "0..*" Result : creates
    processing ..> Sensor : uses read() / is_alert()
    collectors ..> processing : calls process_reading()
    collectors "1" --> "0..*" Result : collects
    reports ..> Result : reads
```

Each reading gives exactly one `Result` (1 to 1), and each `Result` belongs
to at most one `Sensor` through `sensor_id` (an unknown ID has none).
