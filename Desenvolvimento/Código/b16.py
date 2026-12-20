resultado = processing.run(
    "native:countpointsinpolygon",
    {
        "POLYGONS": distritos,
        "POINTS": continente,
        "FIELD": "n_museus",
        "OUTPUT": "TEMPORARY_OUTPUT",
    },
)
contados = resultado["OUTPUT"]
