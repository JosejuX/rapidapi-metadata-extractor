import { createAction, Property } from '@activepieces/pieces-framework';
import { webmetadataAuth } from '../auth';
import { callApi } from '../common';

export const securityAudit = createAction({
  auth: webmetadataAuth,
  name: 'security_audit',
  displayName: 'Security Headers Audit',
  description: "Grade a URL's HTTP security headers (HSTS, CSP, X-Frame-Options, etc.) with a 0-100 score.",
  props: {
    url: Property.ShortText({
      displayName: 'URL',
      description: 'The URL to audit, e.g. https://example.com',
      required: true,
    }),
  },
  async run({ auth, propsValue }) {
    return callApi((auth as { secret_text: string }).secret_text, '/api/v1/security', { url: propsValue.url });
  },
});
