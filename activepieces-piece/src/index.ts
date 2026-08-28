import { createPiece } from '@activepieces/pieces-framework';
import { createCustomApiCallAction } from '@activepieces/pieces-common';
import { PieceCategory } from '@activepieces/shared';
import { webmetadataAuth } from './lib/auth';
import { securityAudit } from './lib/actions/security-audit';
import { seoAudit } from './lib/actions/seo-audit';
import { techStackDetector } from './lib/actions/tech-stack';
import { extractContacts } from './lib/actions/contacts';
import { extractMetadata } from './lib/actions/extract-metadata';
import { domainIntel } from './lib/actions/domain-intel';
import { BASE_URL, RAPIDAPI_HOST } from './lib/common';

export const webmetadataExtractor = createPiece({
  displayName: 'Web Metadata Extractor',
  description:
    'SEO audits, security-header grading, tech-stack detection, contact extraction, and domain intel for any URL. Backed by the Web Metadata, OpenGraph & Contact Extractor API (free tier available on RapidAPI).',
  auth: webmetadataAuth,
  minimumSupportedRelease: '0.36.1',
  logoUrl: 'https://webmetadataextractor.com/assets/logo.png',
  categories: [PieceCategory.CONTENT_AND_FILES, PieceCategory.PRODUCTIVITY],
  authors: ['JosejuX'],
  actions: [
    securityAudit,
    seoAudit,
    techStackDetector,
    extractContacts,
    extractMetadata,
    domainIntel,
    createCustomApiCallAction({
      auth: webmetadataAuth,
      baseUrl: () => BASE_URL,
      authMapping: async (auth) => ({
        'X-RapidAPI-Key': (auth as { secret_text: string }).secret_text,
        'X-RapidAPI-Host': RAPIDAPI_HOST,
      }),
    }),
  ],
  triggers: [],
});
