import { createAction, Property } from '@activepieces/pieces-framework';
import { webmetadataAuth } from '../auth';
import { callApi } from '../common';

export const extractContacts = createAction({
  auth: webmetadataAuth,
  name: 'extract_contacts',
  displayName: 'Extract Contacts',
  description: 'Extract emails, phone numbers, and social media profile links found on a page.',
  props: {
    url: Property.ShortText({
      displayName: 'URL',
      description: 'The URL to scan, e.g. https://example.com/contact',
      required: true,
    }),
  },
  async run({ auth, propsValue }) {
    return callApi((auth as { secret_text: string }).secret_text, '/api/v1/contacts', { url: propsValue.url });
  },
});
