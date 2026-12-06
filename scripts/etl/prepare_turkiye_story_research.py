"""Join the supplied Türkiye research draft to collected taxa without approving release."""
import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit


PUBLISHERS = {
    'plants.ces.ncsu.edu': 'NC State Extension',
    'www.rhs.org.uk': 'Royal Horticultural Society',
    'ipm.missouri.edu': 'University of Missouri Extension',
    'hort.extension.wisc.edu': 'University of Wisconsin Extension',
    'www.kew.org': 'Royal Botanic Gardens, Kew',
    'powo.science.kew.org': 'Royal Botanic Gardens, Kew',
    'udayton.edu': 'University of Dayton Marian Library',
    'tangcenter.uchicago.edu': 'University of Chicago Tang Center',
}


def prepare(research, collection, evidence, gallery):
    if research['schema'] != 'bloomatlas.external-story-research-draft.v1' or research['publicationApproved'] is not False:
        raise ValueError('Expected unapproved research draft')
    if len(research['priority8']) != 8 or len(set(research['all18SeedTaxa'])) != 18:
        raise ValueError('Unexpected research species scope')
    taxa = {s['scientificName']: s for s in collection['species']}
    obs = collection['observations']
    attributions = {a['observationId']: a for a in evidence['attributions']}
    if len(attributions) != len(obs) or {o['id'] for o in obs} != set(attributions):
        raise ValueError('Observation attribution mismatch')
    gallery_by_name = {x['scientificName']: x['imageCandidates'] for x in gallery['items']}
    if set(taxa) != set(research['all18SeedTaxa']) or len(collection['observations']) != 72:
        raise ValueError('Research and collected seed differ')
    items = []
    for draft in research['priority8']:
        name = draft['scientificName']
        species = taxa[name]
        if species['family'] is not None or species['commonName'] is not None:
            raise ValueError('Unexpected curated collector species')
        if draft['status'] != 'PENDING_REVIEW' or draft['runtimeReady'] is not False or draft['galleryRights'] != 'PENDING':
            raise ValueError('Research approval state changed')
        if not draft['taxonSource']['url'].startswith('https://powo.science.kew.org/taxon/'):
            raise ValueError('Kew taxon URL required')
        sources = []
        for source in draft['sources']:
            url = source['url']
            host = urlsplit(url).hostname
            if urlsplit(url).scheme != 'https' or host not in PUBLISHERS or source['access'] not in ('page_read', 'search_excerpt'):
                raise ValueError('Unrecognized source or access level')
            sources.append({'publisher': PUBLISHERS[host], 'url': url, 'accessedAt': research['date'], 'access': source['access']})
        read_sources = [{k: s[k] for k in ('publisher', 'url', 'accessedAt')} for s in sources if s['access'] == 'page_read']
        if not read_sources:
            raise ValueError('No page-read cultural source: ' + name)
        matched = [o for o in obs if o['speciesId'] == species['id']]
        if len(matched) != 4 or any(not o['photoUrl'] for o in matched):
            raise ValueError('Priority observation set changed: ' + name)
        if any(o['sourceUrl'] != attributions[o['id']]['sourceUrl'] for o in matched):
            raise ValueError('Observation provenance mismatch')
        gallery_candidates = gallery_by_name.get(name, [])
        # The common Story shape is staged; research and photo selection still need editorial review.
        cultural = {'text': draft['culturalStoryDraft'], 'scope': draft['culturalScope'],
                    'status': 'source_checked_draft', 'sources': read_sources}
        origin = ({'text': draft['nameOriginDraft'], 'scope': 'English common name or taxon etymology as stated',
                   'status': 'source_checked_draft', 'sources': read_sources} if draft['nameOriginDraft'] else None)
        items.append({'speciesId': species['id'], 'scientificName': name, 'commonName': draft['commonNameEn'],
                      'family': draft['family'], 'taxonomyUrl': draft['taxonSource']['url'],
                      'iNaturalistTaxonUrl': species['sources'][0]['url'],
                      'observationIds': [o['id'] for o in matched],
                      'nameOrigin': origin, 'culturalStory': cultural, 'historicalTimeline': [],
                      'undatedHistoricalPeriods': draft['historicalTimelineDraft'],
                      'galleryMetadataCandidates': gallery_candidates,
                      'oracleProfile': None,
                      'holds': [x for x, pending in (
                          ('name_origin_source', origin is None),
                          ('two_gallery_visual_and_rights_review', len(gallery_candidates) < 2 or draft['galleryRights'] == 'PENDING'),
                          ('oracle_profile', True), ('editorial_review', True)) if pending]})
    if len({x['speciesId'] for x in items}) != 8:
        raise ValueError('Duplicate priority species')
    return {'schemaVersion': '1.0.0', 'status': 'candidate_not_publication_approved',
            'sourceResearchDate': research['date'], 'observationCount': 32, 'items': items,
            'notes': ['No catalogue addition or publication approval.',
                      'Gallery metadata is not visual species identification or rights approval.',
                      'Undated cultural periods are not converted to exact historical years.',
                      'Observation month is not flowering evidence.']}


def main():
    p = argparse.ArgumentParser()
    for name in ('research', 'collection', 'evidence', 'gallery', 'out'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    result = prepare(*(json.loads(getattr(a, k).read_text()) for k in ('research', 'collection', 'evidence', 'gallery')))
    a.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print('staged', len(result['items']), 'species', result['observationCount'], 'observations')


if __name__ == '__main__':
    main()
