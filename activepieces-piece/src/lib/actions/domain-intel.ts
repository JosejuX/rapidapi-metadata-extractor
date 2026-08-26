import { createAction, Property } from '@activepieces/pieces-framework';
import { webmetadataAuth } from '../auth';
import { callApi } from '../common';

export const domainIntel = createAction({
  auth: webmetadataAuth,
  name: 'domain_intel',
  displayName: 'Domain Intel',
  description: 'Look up DNS records and WHOIS info for the domain behind a URL.',
  props: {
    url: Property.ShortText({
      displayName: 'URL',
      description: 'The URL (or bare domain) to look up, e.g. https://example.com',
      required: true,
    }),
  },
  async run({ auth, propsValue }) {
    return callApi((auth as { secret_text: string }).secret_text, '/api/v1/domain', { url: propsValue.url });
  },
});
