import datetime as dt
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from scripts import frontier, news_workflow as workflow

SOURCE = dict(id='test', name='Test publisher', topic='science', url='https://example.org/rss')
ROW = dict(source='test', topic='science', url='https://example.org/one', title='First discovery',
           published='2026-11-10T12:00:00+00:00', collected='2026-11-10T10:30:00-08:00', text='Evidence. ' * 20)
STORY = dict(source_index=0, summary='Researchers report a discovery.',
             significance='It provides new evidence.', tags=['research'])
START = dt.date(2026, 11, 9)


def pr(date='2026-11-10', state='open', merged=False, number=1):
    return dict(number=number, state=state, merged_at='2026-11-10' if merged else None,
                head={'ref': f'news/week-of-2026-11-09-update-{date}'}, base={'sha': 'base', 'ref': 'main'})


class WeeklyBriefings(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for target, value in [('ROOT', self.root), ('SOURCES', [SOURCE])]:
            patcher = patch.object(frontier, target, value); patcher.start(); self.addCleanup(patcher.stop)
        self.page = self.root/'topics/science/2026/week-of-2026-11-09.md'

    def update(self, rows, date=dt.date(2026, 11, 10), indices=None, stories=None):
        def respond(instructions, candidates):
            if instructions.startswith('Choose'):
                return {'indices': list(range(len(candidates))) if indices is None else indices}
            return {'stories': [dict(STORY, source_index=i) for i in range(len(candidates))]
                    if stories is None else stories}

        with patch.object(frontier, 'collect', return_value=(rows, {'test': {'ok': True}})), \
             patch.object(frontier, 'model_json', side_effect=respond) as model:
            frontier.daily(date)
        return model

    def test_collection_archive_uses_batch_date_not_last_source_timestamp(self):
        xml = b'<rss version="2.0"><channel><title>Test</title><item><title>A</title><link>https://example.org/a</link><pubDate>Sun, 01 Nov 2026 00:30:00 GMT</pubDate></item></channel></rss>'
        with patch.object(frontier, 'request', return_value=Mock(content=xml)):
            frontier.collect(date=dt.date(2026, 11, 17))
        self.assertTrue((self.root/'data/articles/2026-11-17.jsonl').exists())
        self.assertTrue((self.root/'data/collections/2026-11-17.json').exists())
        self.assertEqual(len(frontier.records()), 1)

    def test_second_day_reranks_and_preserves_reviewed_prose(self):
        self.update([ROW])
        self.page.write_text(self.page.read_text().replace(STORY['summary'], 'A reviewer corrected this summary.'))
        second = dict(ROW, url='https://example.org/two', title='Second discovery', published='2026-11-11T12:00:00+00:00')
        model = self.update([ROW, second], dt.date(2026, 11, 11))
        text = self.page.read_text()
        self.assertIn('A reviewer corrected this summary.', text)
        self.assertLess(text.index('## First discovery'), text.index('## Second discovery'))
        self.assertEqual(text.count('## First discovery'), 1)
        self.assertEqual(model.call_args.args[1][0]['url'], second['url'])
        self.assertIn('Coverage through 2026-11-11', text)
        self.assertFalse((self.root/'articles').exists())

    def test_rerun_does_not_duplicate_stories_or_call_model(self):
        self.update([ROW]); before = self.page.read_text()
        model = self.update([ROW]); model.assert_not_called()
        self.assertEqual(self.page.read_text(), before)

    def test_removed_source_keeps_published_story_but_cannot_add_archived_stories(self):
        self.update([ROW])
        archived = dict(ROW, url='https://example.org/archived', title='Unselected story')
        frontier.archive_collection(START, [ROW, archived], {})
        with patch.object(frontier, 'SOURCES', [dict(SOURCE, id='replacement')]), \
             patch.object(frontier, 'model_json') as model:
            frontier.generate(START, through=START + dt.timedelta(days=2), regenerate=True)
            model.assert_not_called()
        self.assertIn(ROW['url'], self.page.read_text())
        self.assertNotIn(archived['url'], self.page.read_text())

    def test_different_urls_for_same_event_append_without_dropping(self):
        self.update([ROW]); duplicate = dict(ROW, url='https://another.org/same-event', title='Same event')
        model = self.update([ROW, duplicate], dt.date(2026, 11, 11), indices=[0])
        text = self.page.read_text()
        self.assertEqual(model.call_args.args[1][0]['url'], duplicate['url'])
        self.assertIn('## First discovery', text)
        self.assertIn('## Same event', text)

    def test_unselected_candidates_are_not_retried_every_day(self):
        self.update([ROW], indices=[])
        model = self.update([ROW], dt.date(2026, 11, 11)); model.assert_not_called()

    def test_legacy_processed_urls_are_treated_as_prior(self):
        page = self.root/'topics/science/2026/week-of-2026-11-09.md'
        page.parent.mkdir(parents=True)
        page.write_text('# Science: week-of-2026-11-09\n\nReporting week: November 9–15, 2026\n\n'
                        '## Kept story\n\nSource: [Test](https://example.org/kept)\n\n')
        edition = self.root/'data/editions/week-of-2026-11-09.json'
        edition.parent.mkdir(parents=True)
        edition.write_text(json.dumps({
            'week_of': '2026-11-09', 'through': '2026-11-15', 'finalized': False,
            'processed_urls': {'science': [ROW['url'], 'https://example.org/kept']},
        }))
        with patch.object(frontier, 'model_json') as model:
            frontier.generate(START, through=dt.date(2026, 11, 16), extra_rows=[ROW])
        model.assert_not_called()
        state = json.loads(edition.read_text())
        self.assertTrue(state['finalized'])
        self.assertIn('## Kept story', page.read_text())

    def test_week_rollover_starts_new_page_without_changing_previous_prose(self):
        self.update([ROW]); previous = self.page.read_text()
        next_week = dict(ROW, url='https://example.org/next', published='2026-11-16T12:00:00+00:00')
        self.update([next_week], dt.date(2026, 11, 16))
        self.assertEqual(self.page.read_text(), previous)
        self.assertTrue((self.root/'topics/science/2026/week-of-2026-11-16.md').exists())

    def test_monday_finalization_can_append_late_sunday_story(self):
        self.update([ROW]); late = dict(ROW, url='https://example.org/sunday', title='Sunday discovery',
                                       published='2026-11-16T05:00:00+00:00')
        with patch.object(frontier, 'model_json', side_effect=[{'indices': [0]}, {'stories': [STORY]}]):
            frontier.generate(START, through=dt.date(2026, 11, 16), extra_rows=[ROW, late])
        self.assertIn('## Sunday discovery', self.page.read_text())
        self.assertIn('Reporting period ended.', self.page.read_text())
        state = json.loads((self.root/'data/editions/week-of-2026-11-09.json').read_text())
        self.assertTrue(state['finalized'])

    def test_finalized_week_is_not_rewritten(self):
        self.update([ROW])
        with patch.object(frontier, 'model_json', side_effect=[{'indices': [0]}, {'stories': [STORY]}]):
            frontier.generate(START, through=dt.date(2026, 11, 16), extra_rows=[ROW])
        before = self.page.read_text()
        late = dict(ROW, url='https://example.org/too-late', title='Too late',
                    published='2026-11-16T05:00:00+00:00')
        with patch.object(frontier, 'model_json') as model:
            frontier.generate(START, through=dt.date(2026, 11, 17), extra_rows=[ROW, late])
        model.assert_not_called()
        self.assertEqual(self.page.read_text(), before)
        self.assertNotIn('## Too late', before)

    def test_publication_date_uses_la_week_at_utc_boundary(self):
        sunday = dict(ROW, published='2026-11-09T01:00:00+00:00')
        model = self.update([sunday]); model.assert_not_called()
        self.assertIn('No eligible stories collected.', self.page.read_text())

    def test_daily_cap_appends_without_replacing_prior_picks(self):
        day1 = [dict(ROW, url=f'https://example.org/{i}', title=f'Science news {i}') for i in range(5)]
        self.update(day1)
        day2 = [dict(ROW, url=f'https://example.org/late-{i}', title=f'Late discovery {i}',
                     published='2026-11-11T12:00:00+00:00') for i in range(8)]
        self.update([*day1, *day2], dt.date(2026, 11, 11), indices=[0, 1, 2, 3, 4])
        body = self.page.read_text()
        self.assertEqual(body.count('\n## '), 10)
        for i in range(5):
            self.assertIn(f'## Science news {i}', body)
        self.assertEqual(sum(1 for i in range(8) if f'## Late discovery {i}' in body), 5)

    def test_invalid_response_does_not_overwrite_existing_pages(self):
        self.update([ROW]); before = self.page.read_text()
        second = dict(ROW, url='https://example.org/two')
        with patch.object(frontier, 'model_json', return_value={'indices': [99]}):
            with self.assertRaisesRegex(ValueError, 'source reference'):
                frontier.generate(START, through=dt.date(2026, 11, 11), extra_rows=[second])
        self.assertEqual(self.page.read_text(), before)

    def test_all_source_failure_and_story_limit(self):
        with patch.object(frontier, 'collect', return_value=([], {'test': {'ok': False}})):
            with self.assertRaisesRegex(ValueError, 'No successful collection'): frontier.daily(dt.date(2026, 11, 10))
        with self.assertRaisesRegex(ValueError, 'story count'): self.update([ROW], indices=[0]*6)

    def test_dry_run_does_not_write_files(self):
        with patch.object(frontier, 'collect', return_value=([ROW], {'test': {'ok': True}})), \
             patch.object(frontier, 'model_json', side_effect=[{'indices': [0]}, {'stories': [STORY]}]), patch('builtins.print'):
            frontier.daily(dt.date(2026, 11, 10), dry=True)
        self.assertEqual(list(self.root.iterdir()), [])


class ReviewLifecycle(unittest.TestCase):
    def test_utc_crons_map_to_commands(self):
        noon = dt.datetime.fromisoformat('2026-07-01T12:00:00+00:00')
        self.assertEqual(workflow.scheduled_command(noon, schedule='0 6 * * *'), 'daily')
        self.assertEqual(workflow.scheduled_command(noon, schedule='0 7 * * *'), 'generate')
        self.assertEqual(workflow.scheduled_command(noon, schedule='0 8 * * *'), '')

    def test_delayed_schedule_still_runs_intended_command(self):
        delayed = dt.datetime.fromisoformat('2026-11-24T04:22:10+00:00')
        self.assertEqual(workflow.scheduled_command(delayed, schedule='0 6 * * *'), 'daily')
        self.assertEqual(workflow.scheduled_command(delayed, schedule='0 7 * * *'), 'generate')
        self.assertEqual(workflow.intended_cron_time(delayed, '0 6 * * *').date(), dt.date(2026, 11, 23))
        self.assertEqual(workflow.intended_cron_time(delayed, '0 7 * * *').date(), dt.date(2026, 11, 23))

    def test_open_review_is_resumed_and_reviewer_commits_preserved(self):
        review = pr()
        with patch.object(workflow, 'run', side_effect=['base-head', '', 'review-head', '', '']) as run:
            branch, found = workflow.checkout_review(START, dt.date(2026, 11, 11), [review])
        self.assertEqual(found, review)
        self.assertEqual(branch, review['head']['ref'])
        self.assertIn(('git', 'switch', '-c', branch, 'review-head'), [call.args for call in run.call_args_list])
        self.assertEqual(run.call_args.args, ('git', 'merge', '--no-edit', 'base-head'))

    def test_merged_review_leads_to_fresh_next_day_pr_branch(self):
        with patch.object(workflow, 'run') as run:
            branch, review = workflow.checkout_review(START, dt.date(2026, 11, 11), [pr(state='closed', merged=True)])
        self.assertIsNone(review)
        self.assertEqual(branch, 'news/week-of-2026-11-09-update-2026-11-11')
        run.assert_called_once_with('git', 'switch', '-c', branch)

    def test_same_day_merged_rerun_and_rejected_review_are_preserved(self):
        for review in [pr(state='closed', merged=True), pr(state='closed')]:
            with patch.object(workflow, 'run') as run:
                self.assertEqual(workflow.checkout_review(START, dt.date(2026, 11, 10), [review]), (None, None))
                run.assert_not_called()

    def test_merge_conflict_stops_before_generation(self):
        import subprocess
        with patch.object(workflow, 'run', side_effect=['base', '', 'head', '', subprocess.CalledProcessError(1, 'git merge')]):
            with self.assertRaises(subprocess.CalledProcessError):
                workflow.checkout_review(START, dt.date(2026, 11, 11), [pr()])

    def test_publish_review_merges_pr_and_dispatches_publish_site(self):
        calls = []

        def fake_run(*args):
            calls.append(args)
            if args[:3] == ('git', 'diff', '--cached'):
                return 'topics/science/2026/week-of-2026-11-09.md'
            if args[:2] == ('gh', 'pr') and args[2] == 'view':
                return '42'
            return ''

        with patch.object(workflow, 'run', side_effect=fake_run):
            workflow.publish_review(START, 'news/week-of-2026-11-09-update-2026-11-10', None)
        create = next(call for call in calls if call[:3] == ('gh', 'pr', 'create'))
        self.assertEqual(create[:7], ('gh', 'pr', 'create', '--base', 'main', '--head',
                                      'news/week-of-2026-11-09-update-2026-11-10'))
        self.assertIn(('gh', 'pr', 'merge', '42', '--merge', '--delete-branch'), calls)
        self.assertIn(('gh', 'workflow', 'run', 'publish-site.yaml'), calls)

    def test_merge_pr_retries_transient_base_branch_modified(self):
        import subprocess
        transient = subprocess.CalledProcessError(
            1, ('gh', 'pr', 'merge'), stderr='GraphQL: Base branch was modified. Review and try the merge again.')
        with patch.object(workflow, 'run', side_effect=[transient, '']) as run, \
             patch.object(workflow.time, 'sleep') as sleep:
            workflow.merge_pr('43')
        self.assertEqual(run.call_count, 2)
        sleep.assert_called_once_with(5)

    def test_merge_pr_does_not_retry_other_errors(self):
        import subprocess
        other = subprocess.CalledProcessError(1, ('gh', 'pr', 'merge'), stderr='Pull Request is not mergeable')
        with patch.object(workflow, 'run', side_effect=other) as run, \
             patch.object(workflow.time, 'sleep') as sleep:
            with self.assertRaises(subprocess.CalledProcessError):
                workflow.merge_pr('43')
        self.assertEqual(run.call_count, 1)
        sleep.assert_not_called()

    def test_pending_archive_context_is_kept_when_daily_collect_runs(self):
        with patch.object(workflow, 'pending_records', return_value=[ROW]), \
             patch.object(workflow, 'checkout_review', return_value=('branch', pr())), \
             patch.object(frontier, 'collect', return_value=([], {'test': {'ok': True}})) as collect, \
             patch.object(frontier, 'archive_collection') as archive, \
             patch.object(frontier, 'generate') as generate, patch.object(workflow, 'publish_review'):
            workflow.prepare('daily', dt.date(2026, 11, 11), [pr()])
        self.assertEqual(collect.call_args.kwargs['known_urls'], [ROW['url']])
        self.assertEqual(generate.call_args.args[0], START)
        self.assertEqual(generate.call_args.kwargs['extra_rows'], [ROW])
        archive.assert_called_once()

    def test_generate_defaults_to_current_week_and_finalizes_prior(self):
        prior = START - dt.timedelta(days=7)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            edition = root/'data/editions'/f'week-of-{prior}.json'
            edition.parent.mkdir(parents=True)
            edition.write_text(json.dumps({
                'week_of': str(prior),
                'through': str(prior + dt.timedelta(days=6)),
                'finalized': False,
            }))
            with patch.object(frontier, 'ROOT', root), \
                 patch.object(workflow, 'pending_records', return_value=[]), \
                 patch.object(workflow, 'checkout_review', return_value=('branch', None)), \
                 patch.object(frontier, 'generate') as generate, patch.object(workflow, 'publish_review'):
                workflow.prepare('generate', dt.date(2026, 11, 11), [])
        self.assertEqual([call.args[0] for call in generate.call_args_list], [prior, START])
