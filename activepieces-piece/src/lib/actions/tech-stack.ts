import { createAction, Property } from '@activepieces/pieces-framework';
import { webmetadataAuth } from '../auth';
import { callApi } from '../common';

export const techStackDetector = createAction({
  auth: webmetadataAuth,
  name: 'tech_stack_detector',
  displayName: 'Tech Stack Detector',
  description: 'Fingerprint the CMS/framework/analytics stack (WordPress, Shopify, Next.js, etc.) a URL is built on.',
  props: {
    url: Property.ShortText({
      displayName: 'URL',
      description: 'The URL to inspect, e.g. https://example.com',
      required: true,
    }),
  },
  async run({ auth, propsValue }) {
    return callApi((auth as { secret_text: string }).secret_text, '/api/v1/tech-stack', { url: propsValue.url });
  },
});
