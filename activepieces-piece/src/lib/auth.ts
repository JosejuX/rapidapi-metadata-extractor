import { PieceAuth } from '@activepieces/pieces-framework';
import { httpClient, HttpMethod } from '@activepieces/pieces-common';
import { BASE_URL, RAPIDAPI_HOST } from './common';

export const webmetadataAuth = PieceAuth.SecretText({
  displayName: 'RapidAPI Key',
  description:
    'Your RapidAPI key for the [Web Metadata, OpenGraph & Contact Extractor API](https://rapidapi.com/josejuanjo.coding/api/web-metadata-and-contact-extractor). Subscribe to the free tier to get a key, found on the app\'s Security tab.',
  required: true,
  validate: async ({ auth }) => {
    try {
      await httpClient.sendRequest({
        method: HttpMethod.GET,
        url: `${BASE_URL}/api/v1/security`,
        queryParams: { url: 'https://example.com' },
        headers: {
          'X-RapidAPI-Key': auth,
          'X-RapidAPI-Host': RAPIDAPI_HOST,
        },
      });
      return { valid: true };
    } catch (error) {
      return {
        valid: false,
        error: 'Could not validate this RapidAPI key against the Web Metadata Extractor API.',
      };
    }
  },
});
