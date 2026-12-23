"""Selected disputed areas through 2024. See docs/disputes-asia.md."""

import shapely as s

from correct_america import records


KASHMIR = ('https://blogs.loc.gov/law/2019/10/'
           'falqs-article-370-and-the-removal-of-jammu-and-kashmirs-special-status/')
PAKISTAN_MAP = ('https://assets.publishing.service.gov.uk/media/'
                '6717aaa7d29a0f082ac9c174/Pakistan_Toponymic_Factfile.pdf#page=3')
INDIA_MAP = ('https://assets.publishing.service.gov.uk/media/'
             '6ab67e78997a4b2950ccef41/India_Toponymic_Factfile.pdf')
LAC = ('https://blogs.loc.gov/law/2020/07/'
       'past-bilateral-border-agreements-between-china-and-india-and-the-june-15th-clash/')
SIACHEN = ('https://www.usip.org/sites/default/files/2024-02/'
           'sr_527-2021_india-pakistan_ceasefire_origins_prospects_lessons_learned.pdf#page=7')
KURILS = ('https://www.europarl.europa.eu/RegData/etudes/BRIE/2016/595852/'
          'EPRS_BRI%282016%29595852_EN.pdf#page=3')


def build(add):
    """Supply generalized regional sectors. Party order carries no legal meaning."""
    wanted = {'B00', 'B03', 'B05', 'B06', 'B07', 'B08', 'B09', 'B16', 'B29', 'B45'}
    zones = {r.BRK_A3: s.set_precision(g, 1e-6) for r, g in records('claims10')
             if r.BRK_A3 in wanted}
    assert zones.keys() == wanted
    regions = {r.adm1_code: s.set_precision(g, 1e-6) for r, g in records('states10')
               if r.adm1_code in {'IND-2431', 'IND-3299'}}

    # The 1972 Line of Control provides the temporal anchor for the two sides.
    # Keep the post-2019 administrative division out of earlier views.
    indian_side = zones['B05']
    jammu = indian_side & regions['IND-2431']
    ladakh = indian_side - jammu
    add('Indian-administered Kashmir', 1972, 2018, indian_side,
        ['India', 'Pakistan'], 'India', KASHMIR)
    add('Jammu and Kashmir', 2019, 2024, jammu,
        ['India', 'Pakistan'], 'India', KASHMIR)
    add('Ladakh', 2019, 2024, ladakh,
        ['India', 'Pakistan'], 'India', KASHMIR)
    add('Azad Jammu and Kashmir', 1972, 2024, zones['B09'],
        ['India', 'Pakistan'], 'Pakistan', PAKISTAN_MAP)
    add('Northern Areas', 1972, 2008, zones['B08'],
        ['India', 'Pakistan'], 'Pakistan', KASHMIR)
    add('Gilgit-Baltistan', 2009, 2024, zones['B08'],
        ['India', 'Pakistan'], 'Pakistan', PAKISTAN_MAP)

    # B45 covers opposing positions beyond NJ9842 as well as the glacier.
    add('Siachen sector', 1984, 2024, zones['B45'],
        ['India', 'Pakistan'], '', SIACHEN)

    # Separate the Chinese-administered sectors from the Indian side at Demchok.
    add('Aksai Chin', 1963, 2024, zones['B07'],
        ['China', 'India'], 'China', LAC)
    add('Trans-Karakoram Tract (Shaksgam Valley)', 1963, 2024, zones['B06'],
        ['China', 'India'], 'China', INDIA_MAP + '#page=12')
    add('Demchok sector', 1963, 2024, zones['B03'],
        ['China', 'India'], 'India', INDIA_MAP + '#page=13')

    # The generalized B00 outline reaches into Assam. Retain only the portion
    # of today's Arunachal Pradesh which overlaps the eastern claim footprint.
    eastern = zones['B00'] & regions['IND-3299']
    add('Arunachal Pradesh / Zangnan', 1972, 2024, eastern,
        ['China', 'India'], 'India', INDIA_MAP + '#page=12')

    # B16 excludes the UN separation area and Shebaa Farms.
    add('Occupied Syrian Golan', 1981, 2024, zones['B16'],
        ['Israel', 'Syria'], 'Israel',
        'https://www.un.org/unispal/en/document/auto-insert-180751/')

    # B29 covers four island groups. Match the atlas handover at 1991/1992.
    name = 'Southern Kurils / Northern Territories'
    add(name, 1956, 1991, zones['B29'],
        ['Japan', 'Soviet Union'], 'Soviet Union', KURILS)
    add(name, 1992, 2024, zones['B29'],
        ['Japan', 'Russia'], 'Russia', KURILS)
