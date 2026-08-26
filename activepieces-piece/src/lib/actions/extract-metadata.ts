import { createAction, Property } from '@activepieces/pieces-framework';
import { webmetadataAuth } from '../auth';
import { callApi } from '../common';

export const extractMetadata = createAction({
  auth: webmetadataAuth,
  name: 'extract_metadata',
  displayName: 'Extract Metadata',
  description: 'Extract title, description, OpenGraph/Twitter Card tags, and favicon from a URL.',
  props: {
    url: Property.ShortText({
      displayName: 'URL',
      description: 'The URL to extract from, e.g. https://example.com',
      required: true,
    }),
    fields: Property.ShortText({
      displayName: 'Fields',
      description: 'Optional comma-separated list of fields to limit the response to (e.g. "title,description,og").',
      required: false,
    }),
  },
  async run({ auth, propsValue }) {
    return callApi((auth as { secret_text: string }).secret_text, '/api/v1/extract', {
      url: propsValue.url,
      ...(propsValue.fields ? { fields: propsValue.fields } : {}),
    });
  },
});
