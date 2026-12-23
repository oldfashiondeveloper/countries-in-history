"""Selected interstate land claims in Europe, the Americas and the South Atlantic.

See docs/disputes-west.md for the dating rules and the distinction between
effective administration and sovereignty. The source polygons are generalized.
"""

from correct_america import records


def build(add):
    areas = {r["BRK_A3"]: g for r, g in records("claims10")}

    # This is a claims layer. Crimea, Sevastopol and all four oblasts remain
    # within Ukraine's internationally recognized borders. The 2022 records
    # show the extent claimed, never a front line or an area of uniform control.
    add("Crimea and Sevastopol", 2014, 2024, areas["B89"],
        ["Ukraine", "Russia"], "Russia",
        "https://mandates.un.org/mandate/A/RES/68/262")
    oblasts = {
        "UA-09": "Luhansk Oblast",
        "UA-14": "Donetsk Oblast",
        "UA-23": "Zaporizhzhia Oblast",
        "UA-65": "Kherson Oblast",
    }
    regions = {r["iso_3166_2"]: g for r, g in records("states10")
               if r["adm0_a3"] == "UKR" and r["iso_3166_2"] in oblasts}
    for code, name in oblasts.items():
        add(name, 2022, 2024, regions[code], ["Ukraine", "Russia"], "",
            "https://mandates.un.org/mandate/A/RES/ES-11/4")

    add("Gibraltar", 1965, 2024, areas["B55"],
        ["Spain", "United Kingdom"], "United Kingdom",
        "https://mandates.un.org/mandate/A/RES/2070%28XX%29")

    # The 2022 boundary agreement divided the island between the two parties.
    add("Tartupaluk (Hans Island)", 1973, 2021, areas["B21"],
        ["Canada", "Denmark"], "",
        "https://www.canada.ca/en/global-affairs/news/2022/06/boundary-dispute.html")
    add("Navassa Island", 1872, 2024, areas["B34"],
        ["Haiti", "United States"], "United States",
        "https://history.state.gov/historicaldocuments/frus1932v05/d748")

    # Separate the mainland from the cayes. The first polygon covers a
    # conservative portion of the area south of the Sibun claimed in 1999.
    mainland = max(areas["B51"].geoms, key=lambda g: g.area)
    add("Southern Belize", 1999, 2024, mainland,
        ["Belize", "Guatemala"], "Belize",
        "https://belizereferendum.gov.bz/files/Legal%20Opinion%202002%20English.pdf#page=12")
    add("Sapodilla Cayes", 2022, 2024, areas["B80"],
        ["Belize", "Guatemala", "Honduras"], "Belize",
        "https://fisheries.gov.bz/wp-content/uploads/2023/03/20211210_SCMR_ManagementPlan.Fisheries.pdf#page=36")

    add("Essequibo", 1966, 2024, areas["B56"],
        ["Guyana", "Venezuela"], "Guyana",
        "https://digitallibrary.un.org/record/4029640/files/S_2023_956-EN.pdf#page=14")
    add("New River Triangle (Tigri)", 1975, 2024, areas["B15"],
        ["Guyana", "Suriname"], "Guyana",
        "https://gov.sr/minister-ramdin-gaat-in-op-actuele-ontwikkelingen-buitenlandsbeleid/")
    add("Litani–Marouini area", 1975, 2024, areas["B14"],
        ["France", "Suriname"], "France",
        "https://www.assemblee-nationale.fr/dyn/15/rapports/ceorpguy/l15b4404_rapport-enquete.pdf#page=67")
    add("Rincón de Artigas", 1934, 2024, areas["B92"],
        ["Brazil", "Uruguay"], "Brazil",
        "https://files.cercomp.ufg.br/weby/up/51/o/Artigo_Confins_Fronteira_Brasil-Uruguai.pdf#page=7")
    add("Ilha Brasileira", 1940, 2024, areas["B85"],
        ["Brazil", "Uruguay"], "Brazil",
        "https://files.cercomp.ufg.br/weby/up/51/o/Artigo_Confins_Fronteira_Brasil-Uruguai.pdf#page=8")

    # Year-end snapshots leave the temporary occupations of 1982 to the
    # battle layer. The archipelagos have different documented claim dates.
    add("Falkland Islands (Malvinas)", 1833, 2024, areas["B12"],
        ["Argentina", "United Kingdom"], "United Kingdom",
        "https://digitallibrary.un.org/record/1484940/files/A_AC-109_2018_6-EN.pdf#page=3")
    add("South Georgia", 1927, 2024, areas["B32"],
        ["Argentina", "United Kingdom"], "United Kingdom",
        "https://gov.gs/about-sgssi/")
    add("South Sandwich Islands", 1948, 2024, areas["B33"],
        ["Argentina", "United Kingdom"], "United Kingdom",
        "https://gov.gs/about-sgssi/")
