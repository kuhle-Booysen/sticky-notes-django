from django.test import TestCase
from django.urls import reverse

from .forms import NoteForm
from .models import Note


class NoteModelTests(TestCase):
    """Covers the Note model itself, independent of any view."""

    def test_str_returns_title(self):
        note = Note.objects.create(title='Shopping list', content='Milk, eggs')
        self.assertEqual(str(note), 'Shopping list')

    def test_notes_ordered_newest_first(self):
        first = Note.objects.create(title='First', content='...')
        second = Note.objects.create(title='Second', content='...')
        notes = list(Note.objects.all())
        self.assertEqual(notes, [second, first])

    def test_created_at_and_updated_at_are_set_automatically(self):
        note = Note.objects.create(title='Timed note', content='...')
        self.assertIsNotNone(note.created_at)
        self.assertIsNotNone(note.updated_at)

    def test_updated_at_changes_on_save(self):
        note = Note.objects.create(title='Original', content='...')
        original_updated_at = note.updated_at
        note.title = 'Changed'
        note.save()
        self.assertGreater(note.updated_at, original_updated_at)


class NoteFormTests(TestCase):
    """Covers form-level validation used by the create/update use cases."""

    def test_valid_data_passes(self):
        form = NoteForm(data={'title': 'Valid note', 'content': 'Some content'})
        self.assertTrue(form.is_valid())

    def test_blank_title_is_rejected(self):
        form = NoteForm(data={'title': '', 'content': 'Some content'})
        self.assertFalse(form.is_valid())
        self.assertIn('title', form.errors)

    def test_blank_content_is_rejected(self):
        form = NoteForm(data={'title': 'A title', 'content': ''})
        self.assertFalse(form.is_valid())
        self.assertIn('content', form.errors)

    def test_title_over_max_length_is_rejected(self):
        form = NoteForm(data={'title': 'x' * 201, 'content': 'Some content'})
        self.assertFalse(form.is_valid())
        self.assertIn('title', form.errors)


class ViewNotesUseCaseTests(TestCase):
    """Use case: View notes."""

    def test_empty_state_shows_helpful_message(self):
        response = self.client.get(reverse('note_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "don't have any notes yet")

    def test_list_shows_existing_notes(self):
        Note.objects.create(title='Original', content='Original content')
        response = self.client.get(reverse('note_list'))
        self.assertContains(response, 'Original')

    def test_list_shows_multiple_notes_newest_first(self):
        Note.objects.create(title='Older note', content='...')
        Note.objects.create(title='Newer note', content='...')
        response = self.client.get(reverse('note_list'))
        content = response.content.decode()
        self.assertLess(content.index('Newer note'), content.index('Older note'))


class CreateNoteUseCaseTests(TestCase):
    """Use case: Create note."""

    def test_get_create_form_renders(self):
        response = self.client.get(reverse('note_create'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'New note')

    def test_valid_post_creates_note_and_redirects(self):
        response = self.client.post(reverse('note_create'), {
            'title': 'New note',
            'content': 'New content',
        })
        self.assertRedirects(response, reverse('note_list'))
        self.assertTrue(Note.objects.filter(title='New note').exists())

    def test_invalid_post_does_not_create_note(self):
        response = self.client.post(reverse('note_create'), {
            'title': '',
            'content': 'Missing a title',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Note.objects.filter(content='Missing a title').exists())

    def test_invalid_post_redisplays_form_with_errors(self):
        response = self.client.post(reverse('note_create'), {
            'title': '',
            'content': 'Missing a title',
        })
        self.assertContains(response, 'This field is required')


class UpdateNoteUseCaseTests(TestCase):
    """Use case: Update note."""

    def setUp(self):
        self.note = Note.objects.create(title='Original', content='Original content')

    def test_get_update_form_prefills_existing_data(self):
        response = self.client.get(reverse('note_update', args=[self.note.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Original')

    def test_valid_post_updates_note_and_redirects(self):
        response = self.client.post(reverse('note_update', args=[self.note.pk]), {
            'title': 'Updated title',
            'content': 'Updated content',
        })
        self.assertRedirects(response, reverse('note_list'))
        self.note.refresh_from_db()
        self.assertEqual(self.note.title, 'Updated title')

    def test_invalid_post_does_not_change_note(self):
        self.client.post(reverse('note_update', args=[self.note.pk]), {
            'title': '',
            'content': 'Updated content',
        })
        self.note.refresh_from_db()
        self.assertEqual(self.note.title, 'Original')

    def test_update_nonexistent_note_returns_404(self):
        response = self.client.get(reverse('note_update', args=[9999]))
        self.assertEqual(response.status_code, 404)


class DeleteNoteUseCaseTests(TestCase):
    """Use case: Delete note."""

    def setUp(self):
        self.note = Note.objects.create(title='Original', content='Original content')

    def test_get_shows_confirmation_page_without_deleting(self):
        response = self.client.get(reverse('note_delete', args=[self.note.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Are you sure')
        self.assertTrue(Note.objects.filter(pk=self.note.pk).exists())

    def test_post_deletes_note_and_redirects(self):
        response = self.client.post(reverse('note_delete', args=[self.note.pk]))
        self.assertRedirects(response, reverse('note_list'))
        self.assertFalse(Note.objects.filter(pk=self.note.pk).exists())

    def test_delete_nonexistent_note_returns_404(self):
        response = self.client.get(reverse('note_delete', args=[9999]))
        self.assertEqual(response.status_code, 404)
