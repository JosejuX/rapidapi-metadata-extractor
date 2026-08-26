import { httpClient, HttpMethod } from '@activepieces/pieces-common';

export const BASE_URL = 'https://web-metadata-and-contact-extractor.p.rapidapi.com';
export const RAPIDAPI_HOST = 'web-metadata-and-contact-extractor.p.rapidapi.com';

export async function callApi(
  apiKey: string,
  path: string,
  queryParams: Record<string, string>
) {
  const response = await httpClient.sendRequest({
    method: HttpMethod.GET,
    url: `${BASE_URL}${path}`,
    queryParams,
    headers: {
      'X-RapidAPI-Key': apiKey,
      'X-RapidAPI-Host': RAPIDAPI_HOST,
    },
  });
  return response.body;
}
