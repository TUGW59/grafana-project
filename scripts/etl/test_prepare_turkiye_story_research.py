import unittest

from prepare_turkiye_story_research import prepare


def fixtures():
    names = [f'Genus species{i}' for i in range(18)]
    species = [{'id': f'genus-species{i}', 'scientificName': name,
                'commonName': None, 'family': None,
                'sources': [{'url': f'https://www.inaturalist.org/taxa/{100+i}'}]}
               for i, name in enumerate(names)]
    observations = [{'id': f'inat-{i*4+j}', 'speciesId': species[i]['id'],
                     'sourceUrl': f'https://www.inaturalist.org/observations/{i*4+j}',
                     'photoUrl': 'https://example.org/photo.jpg'}
                    for i in range(18) for j in range(4)]
    priority = [{'scientificName': names[i], 'commonNameEn': f'Flower {i}',
                 'family': 'Testaceae', 'taxonSource': {'url': f'https://powo.science.kew.org/taxon/{i}-1'},
                 'culturalStoryDraft': f'Source-backed test {i}', 'culturalScope': 'Test scope',
                 'nameOriginDraft': None if i in (2, 6) else f'Origin {i}',
                 'historicalTimelineDraft': [],
                 'sources': [{'url': 'https://www.kew.org/test', 'access': 'page_read'}],
                 'status': 'PENDING_REVIEW', 'runtimeReady': False, 'galleryRights': 'PENDING'}
                for i in range(8)]
    research = {'schema': 'bloomatlas.external-story-research-draft.v1',
                'publicationApproved': False, 'date': '2026-12-06',
                'all18SeedTaxa': names, 'priority8': priority}
    collection = {'species': species, 'observations': observations}
    evidence = {'attributions': [{'observationId': o['id'], 'sourceUrl': o['sourceUrl']}
                                 for o in observations]}
    gallery = {'items': [{'scientificName': name, 'imageCandidates': [{'filePage': 'https://commons.wikimedia.org/a'},
                                                                      {'filePage': 'https://commons.wikimedia.org/b'}]}
                         for name in names[:8]]}
    return research, collection, evidence, gallery


class PriorityStoryResearchTest(unittest.TestCase):
    def test_exact_join_and_unapproved_story_contract(self):
        result = prepare(*fixtures())
        self.assertEqual((len(result['items']), result['observationCount']), (8, 32))
        self.assertEqual(result['status'], 'candidate_not_publication_approved')
        for item in result['items']:
            self.assertEqual(len(item['observationIds']), 4)
            self.assertEqual(len(item['galleryMetadataCandidates']), 2)
            self.assertEqual(item['culturalStory']['status'], 'source_checked_draft')
            self.assertIsNone(item['oracleProfile'])
            self.assertIn('editorial_review', item['holds'])
            self.assertEqual(item['historicalTimeline'], [])
        self.assertEqual(sum(item['nameOrigin'] is None for item in result['items']), 2)

    def test_rejects_changed_observation_identity(self):
        values = fixtures()
        values[1]['observations'][0]['sourceUrl'] = 'https://www.inaturalist.org/observations/0a'
        with self.assertRaisesRegex(ValueError, 'provenance mismatch'):
            prepare(*values)

    def test_rejects_approval_from_external_draft(self):
        values = fixtures()
        values[0]['publicationApproved'] = True
        with self.assertRaisesRegex(ValueError, 'unapproved research draft'):
            prepare(*values)


if __name__ == '__main__':
    unittest.main()
