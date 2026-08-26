import { createAction, Property } from '@activepieces/pieces-framework';
import { webmetadataAuth } from '../auth';
import { callApi } from '../common';

export const seoAudit = createAction({
  auth: webmetadataAuth,
  name: 'seo_audit',
  displayName: 'SEO Audit',
  description: 'Run an on-page SEO diagnostic on a URL: title/description checks, heading structure, image alt coverage, and more.',
  props: {
    url: Property.ShortText({
      displayName: 'URL',
      description: 'The URL to audit, e.g. https://example.com',
      required: true,
    }),
  },
  async run({ auth, propsValue }) {
    return callApi((auth as { secret_text: string }).secret_text, '/api/v1/seo-audit', { url: propsValue.url });
  },
});
