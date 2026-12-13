class Measures:
    names = {
        "temp_max": "Maximum temperature",
        "temp_min": "Minimum temperature",
        "precipitation": "Precipitation",
    }

    def label(self, measure: str) -> str:
        return self.names[measure]

    def __contains__(self, measure: str) -> bool:
        return measure in self.names

    def __iter__(self):
        return iter(self.names)


measures = Measures()
