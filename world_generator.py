"""City street grid shared with the WebGL world generator."""
STREETS_X = [-414,-387,-360,-333,-306,-279,-252,-225,-198,-171,-144,-115,-81,-54,-27,0,27,54,81,108,135,162,189,216,243]
STREETS_Z = [-324,-297,-270,-243,-216,-189,-162,-135,-108,-81,-54,-27,-13,13,27,54,81,108,135,162,189,216,243,270,297,324]
BASE_WIDTHS_X = [14,12,13,15,11,13,14,10,13,10,13,11,12,13,8,16,14,8,12,13,12,14,13,12,14]
BASE_WIDTHS_Z = [13,12,14,13,11,13,11,12,13,10,15,9,9,9,10,15,10,13,12,11,13,11,14,12,13,14]


def generate_city_grid():
    """Return a fresh grid matching the original city layout."""
    return {
        "xs": list(STREETS_X),
        "zs": list(STREETS_Z),
        "widthsX": [width + 5 for width in BASE_WIDTHS_X],
        "widthsZ": [width + 5 for width in BASE_WIDTHS_Z],
    }
