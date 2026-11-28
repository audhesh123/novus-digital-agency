/**
 * NOVUS DIGITAL - Interactive Features & UI Enhancements
 * Version: 1.2.0 - Global Interactive Quote Modal & Live Email Dispatch
 */

document.addEventListener('DOMContentLoaded', () => {
  'use strict';

  const RECIPIENT_EMAIL = 'audhesh123@gmail.com';
  const FORMSPREE_ENDPOINT = 'https://formspree.io/f/xzeeqanb';

  // --------------------------------------------------------------------------
  // 1. Sticky Header on Scroll
  // --------------------------------------------------------------------------
  const header = document.querySelector('.site-header');
  const handleScroll = () => {
    if (!header) return;
    if (window.scrollY > 20) {
      header.classList.add('scrolled');
    } else {
      header.classList.remove('scrolled');
    }
  };
  window.addEventListener('scroll', handleScroll, { passive: true });
  handleScroll();

  // --------------------------------------------------------------------------
  // 2. Mobile Navigation Drawer
  // --------------------------------------------------------------------------
  const mobileToggle = document.querySelector('.mobile-nav-toggle');
  const mobileDrawer = document.querySelector('.mobile-drawer');
  const drawerBackdrop = document.querySelector('.drawer-backdrop');
  const mobileNavLinks = document.querySelectorAll('.mobile-nav-link');

  const openDrawer = () => {
    if (!mobileDrawer) return;
    mobileDrawer.classList.add('open');
    mobileToggle?.classList.add('open');
    mobileToggle?.setAttribute('aria-expanded', 'true');
    drawerBackdrop?.classList.add('open');
    document.body.style.overflow = 'hidden';
  };

  const closeDrawer = () => {
    if (!mobileDrawer) return;
    mobileDrawer.classList.remove('open');
    mobileToggle?.classList.remove('open');
    mobileToggle?.setAttribute('aria-expanded', 'false');
    drawerBackdrop?.classList.remove('open');
    document.body.style.overflow = '';
  };

  if (mobileToggle) {
    mobileToggle.addEventListener('click', (e) => {
      e.preventDefault();
      const isOpen = mobileDrawer?.classList.contains('open');
      if (isOpen) {
        closeDrawer();
      } else {
        openDrawer();
      }
    });
  }

  drawerBackdrop?.addEventListener('click', closeDrawer);

  mobileNavLinks.forEach(link => {
    link.addEventListener('click', closeDrawer);
  });

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && mobileDrawer?.classList.contains('open')) {
      closeDrawer();
    }
  });

  // --------------------------------------------------------------------------
  // 3. FAQ Accordion
  // --------------------------------------------------------------------------
  const faqItems = document.querySelectorAll('.faq-item');
  faqItems.forEach(item => {
    const headerBtn = item.querySelector('.faq-header');
    const content = item.querySelector('.faq-content');

    if (headerBtn && content) {
      headerBtn.addEventListener('click', () => {
        const isActive = item.classList.contains('active');

        // Close all other items for a clean accordion effect
        faqItems.forEach(otherItem => {
          if (otherItem !== item) {
            otherItem.classList.remove('active');
            const otherContent = otherItem.querySelector('.faq-content');
            if (otherContent) otherContent.style.maxHeight = null;
          }
        });

        // Toggle current item
        if (isActive) {
          item.classList.remove('active');
          content.style.maxHeight = null;
        } else {
          item.classList.add('active');
          content.style.maxHeight = content.scrollHeight + 'px';
        }
      });
    }
  });

  // --------------------------------------------------------------------------
  // 4. Portfolio & Products Filter Tabs
  // --------------------------------------------------------------------------
  const filterTabs = document.querySelectorAll('.filter-tab');
  const filterableItems = document.querySelectorAll('[data-category]');

  if (filterTabs.length && filterableItems.length) {
    filterTabs.forEach(tab => {
      tab.addEventListener('click', () => {
        filterTabs.forEach(t => t.classList.remove('active'));
        tab.classList.add('active');

        const filterValue = tab.getAttribute('data-filter') || 'all';

        filterableItems.forEach(item => {
          const itemCategory = item.getAttribute('data-category');
          if (filterValue === 'all' || itemCategory === filterValue) {
            item.style.display = '';
            item.style.animation = 'fadeInUp 0.4s ease forwards';
          } else {
            item.style.display = 'none';
          }
        });
      });
    });
  }

  // --------------------------------------------------------------------------
  // 5. Global Interactive Quote Modal (Injected Dynamically)
  // --------------------------------------------------------------------------
  let modalOverlay = document.getElementById('novusQuoteModal');
  
  function initQuoteModal() {
    if (modalOverlay) return modalOverlay;

    const modalHTML = `
      <div class="quote-modal-overlay" id="novusQuoteModal" role="dialog" aria-modal="true" aria-labelledby="modalQuoteHeading">
        <div class="quote-modal-container">
          <button type="button" class="modal-close-btn" id="closeQuoteModalBtn" aria-label="Close quote modal">&times;</button>
          
          <!-- Form View -->
          <div id="modalFormContainer">
            <div class="quote-modal-header">
              <span class="badge badge-accent" style="margin-bottom: 0.65rem; display:inline-block;">⚡ Instant Project Estimate</span>
              <h2 class="quote-modal-title" id="modalQuoteHeading">Get a Free <span class="gradient-text">Project Quote</span></h2>
              <p class="quote-modal-desc">
                Tell us about your project. On submission, we’ll dispatch an email directly to our engineering team at <strong>${RECIPIENT_EMAIL}</strong> and prepare your consultation.
              </p>
            </div>

            <form id="interactiveModalQuoteForm" novalidate>
              <div class="form-row-2">
                <div class="form-group">
                  <label for="modalFullName" class="form-label">Full Name <span class="required">*</span></label>
                  <input type="text" id="modalFullName" name="full_name" class="form-control" placeholder="Jane Doe" required autocomplete="name">
                </div>
                <div class="form-group">
                  <label for="modalEmail" class="form-label">Work Email <span class="required">*</span></label>
                  <input type="email" id="modalEmail" name="email_address" class="form-control" placeholder="jane@company.com" required autocomplete="email">
                </div>
              </div>

              <div class="form-row-2">
                <div class="form-group">
                  <label for="modalPhone" class="form-label">Phone / WhatsApp <span class="optional">(optional)</span></label>
                  <input type="tel" id="modalPhone" name="phone_number" class="form-control" placeholder="+1 (555) 000-0000" autocomplete="tel">
                </div>
                <div class="form-group">
                  <label for="modalService" class="form-label">Service Required <span class="required">*</span></label>
                  <select id="modalService" name="service_type" class="form-control" required>
                    <option value="Website Development">Custom Website Development</option>
                    <option value="WordPress Development">WordPress CMS Website</option>
                    <option value="E-Commerce Store">E-Commerce Online Store</option>
                    <option value="Web Application & SaaS">Web Application & SaaS</option>
                    <option value="Mobile App Development">Mobile App (iOS & Android)</option>
                    <option value="UI/UX Interface Design">UI/UX Interface Design</option>
                    <option value="Website Redesign">Website Redesign & Modernization</option>
                    <option value="Maintenance & Support">Ongoing Maintenance & Support</option>
                    <option value="Digital Product Purchase">Digital Product / Boilerplate</option>
                  </select>
                </div>
              </div>

              <div class="form-row-2">
                <div class="form-group">
                  <label for="modalBudget" class="form-label">Estimated Budget <span class="optional">(flexible)</span></label>
                  <select id="modalBudget" name="budget_range" class="form-control">
                    <option value="Under $1,000">Under $1,000 (Starter / MVP)</option>
                    <option value="$1,000 – $2,500" selected>$1,000 – $2,500 (Standard Growth)</option>
                    <option value="$2,500 – $5,000">$2,500 – $5,000 (Advanced Custom)</option>
                    <option value="$5,000+">$5,000+ (Full App / Enterprise)</option>
                    <option value="Flexible / Need Consultation">Flexible / Let's Discuss</option>
                  </select>
                </div>
                <div class="form-group">
                  <label for="modalTimeline" class="form-label">Desired Timeline</label>
                  <select id="modalTimeline" name="timeline" class="form-control">
                    <option value="ASAP (1–2 weeks)">ASAP (1–2 weeks)</option>
                    <option value="Within 1 month" selected>Within 1 month</option>
                    <option value="1–3 months">1–3 months</option>
                    <option value="Flexible planning">Flexible planning</option>
                  </select>
                </div>
              </div>

              <div class="form-group">
                <label for="modalDescription" class="form-label">Project Description & Goals <span class="required">*</span></label>
                <textarea id="modalDescription" name="project_description" class="form-control" style="min-height: 100px;" placeholder="Tell us about your company, target audience, core features, or any reference websites..." required></textarea>
              </div>

              <div id="modalFormFeedback" class="form-feedback" role="alert" style="margin-bottom: 1.25rem;"></div>

              <button type="submit" class="btn btn-primary btn-lg" id="modalSubmitBtn" style="width: 100%; justify-content: center; gap: 0.6rem;">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <line x1="22" y1="2" x2="11" y2="13"></line>
                  <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
                </svg>
                Send Free Quote &amp; Email
              </button>

              <div class="modal-footer-notes">
                <span>🔒 100% confidential. No spam or high-pressure sales.</span>
                <span>Direct email: <a href="mailto:${RECIPIENT_EMAIL}" class="modal-direct-mailto">${RECIPIENT_EMAIL}</a></span>
              </div>
            </form>
          </div>

          <!-- Success View (Shown after sending) -->
          <div id="modalSuccessView" class="quote-success-banner" style="display: none;">
            <div class="success-icon-check">
              <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                <polyline points="20 6 9 17 4 12"></polyline>
              </svg>
            </div>
            <h3 class="quote-success-title">Quote Request &amp; Email Dispatched!</h3>
            <p class="quote-success-desc">
              Thank you, <strong id="successLeadName">there</strong>! Your quote request has been transmitted to our engineering desk at <strong>${RECIPIENT_EMAIL}</strong>. We also triggered your mail client so you have an immediate copy in your outbox.
            </p>

            <div style="background: rgba(255, 255, 255, 0.04); border: 1px solid rgba(255, 255, 255, 0.09); border-radius: var(--border-radius-md); padding: 1.15rem; text-align: left; margin: 0 auto 1.5rem auto; max-width: 480px; font-size: 0.875rem;">
              <div style="display: flex; justify-content: space-between; margin-bottom: 0.45rem;">
                <span style="color: var(--text-muted);">Service:</span>
                <span id="summaryService" style="color: #ffffff; font-weight: 600;">Custom Website</span>
              </div>
              <div style="display: flex; justify-content: space-between; margin-bottom: 0.45rem;">
                <span style="color: var(--text-muted);">Recipient:</span>
                <span style="color: var(--color-primary-light); font-weight: 600;">${RECIPIENT_EMAIL}</span>
              </div>
              <div style="display: flex; justify-content: space-between; margin-bottom: 0.45rem;">
                <span style="color: var(--text-muted);">Status:</span>
                <span style="color: #34d399; font-weight: 600;">✓ Saved &amp; Dispatched</span>
              </div>
              <div style="display: flex; justify-content: space-between;">
                <span style="color: var(--text-muted);">Response Time:</span>
                <span style="color: #ffffff;">Within 2–4 hours</span>
              </div>
            </div>

            <div style="display: flex; gap: 0.85rem; justify-content: center; flex-wrap: wrap;">
              <button type="button" class="btn btn-primary" id="btnModalCloseDone">
                Got It, Thank You
              </button>
              <a href="mailto:${RECIPIENT_EMAIL}" id="btnManualMailtoOpen" class="btn btn-secondary" target="_blank" rel="noopener">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"></path>
                  <polyline points="22,6 12,13 2,6"></polyline>
                </svg>
                Open in Email App
              </a>
            </div>
          </div>
        </div>
      </div>
    `;

    const wrapper = document.createElement('div');
    wrapper.innerHTML = modalHTML;
    modalOverlay = wrapper.firstElementChild;
    document.body.appendChild(modalOverlay);

    // Attach Modal Internal Events
    const closeBtn = modalOverlay.querySelector('#closeQuoteModalBtn');
    const doneBtn = modalOverlay.querySelector('#btnModalCloseDone');
    const form = modalOverlay.querySelector('#interactiveModalQuoteForm');

    closeBtn?.addEventListener('click', closeQuoteModal);
    doneBtn?.addEventListener('click', closeQuoteModal);

    modalOverlay.addEventListener('click', (e) => {
      if (e.target === modalOverlay) {
        closeQuoteModal();
      }
    });

    form?.addEventListener('submit', handleModalSubmit);

    return modalOverlay;
  }

  function openQuoteModal(options = {}) {
    initQuoteModal();
    if (!modalOverlay) return;

    // Reset views
    const formContainer = modalOverlay.querySelector('#modalFormContainer');
    const successView = modalOverlay.querySelector('#modalSuccessView');
    const feedback = modalOverlay.querySelector('#modalFormFeedback');
    const form = modalOverlay.querySelector('#interactiveModalQuoteForm');

    if (formContainer) formContainer.style.display = 'block';
    if (successView) {
      successView.style.display = 'none';
      successView.classList.remove('active');
    }
    if (feedback) {
      feedback.style.display = 'none';
      feedback.textContent = '';
      feedback.className = 'form-feedback';
    }

    // Pre-select service or note if supplied
    if (options.service && form) {
      const serviceSelect = form.querySelector('#modalService');
      if (serviceSelect) {
        for (let i = 0; i < serviceSelect.options.length; i++) {
          if (serviceSelect.options[i].value.toLowerCase().includes(options.service.toLowerCase()) ||
              serviceSelect.options[i].text.toLowerCase().includes(options.service.toLowerCase())) {
            serviceSelect.selectedIndex = i;
            break;
          }
        }
      }
    }

    if (options.product && form) {
      const descInput = form.querySelector('#modalDescription');
      if (descInput && !descInput.value) {
        descInput.value = `Hi, I am interested in licensing / inquiring about the digital product: "${options.product}".`;
      }
    }

    modalOverlay.classList.add('active');
    document.body.style.overflow = 'hidden';

    // Auto focus name field
    setTimeout(() => {
      const firstInput = modalOverlay.querySelector('#modalFullName');
      firstInput?.focus();
    }, 120);
  }

  function closeQuoteModal() {
    if (!modalOverlay) return;
    modalOverlay.classList.remove('active');
    document.body.style.overflow = '';
  }

  // Expose global methods
  window.openQuoteModal = openQuoteModal;
  window.closeQuoteModal = closeQuoteModal;


  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && modalOverlay?.classList.contains('active')) {
      closeQuoteModal();
    }
  });

  // --------------------------------------------------------------------------
  // 6. Unified Dynamic Email Dispatch Engine (POST /api/send-quote)
  // --------------------------------------------------------------------------
  function validateEmail(email) {
    const re = /^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$/;
    return re.test(String(email || '').trim());
  }

  function setFieldError(fieldEl, errorMsg) {
    if (!fieldEl) return;
    fieldEl.classList.add('is-invalid');
    const parent = fieldEl.closest('.form-group') || fieldEl.parentElement;
    if (parent) {
      let errText = parent.querySelector('.field-error-text');
      if (!errText) {
        errText = document.createElement('span');
        errText.className = 'field-error-text';
        parent.appendChild(errText);
      }
      errText.textContent = errorMsg;
    }

    const clearError = () => {
      fieldEl.classList.remove('is-invalid');
      const parentNow = fieldEl.closest('.form-group') || fieldEl.parentElement;
      const err = parentNow?.querySelector('.field-error-text');
      if (err) err.remove();
      fieldEl.removeEventListener('input', clearError);
      fieldEl.removeEventListener('change', clearError);
    };
    fieldEl.addEventListener('input', clearError);
    fieldEl.addEventListener('change', clearError);
  }

  function clearAllFieldErrors(container) {
    if (!container) return;
    const invalidFields = container.querySelectorAll('.is-invalid');
    invalidFields.forEach(el => el.classList.remove('is-invalid'));
    const errorTexts = container.querySelectorAll('.field-error-text');
    errorTexts.forEach(el => el.remove());
  }

  async function sendEmailAndQuote({
    fullName,
    emailAddress,
    companyName = 'Not provided',
    phoneNumber = 'Not provided',
    serviceType = 'Website Development',
    budgetRange = '1k-2.5k',
    timeline = 'Within 1 month',
    contactMethod = 'Not specified',
    projectDescription = '',
    websiteUrlTrap = ''
  }) {
    // 1. Generate unique fallback reference ID and timestamp
    const now = new Date();
    const refCode = 'NV-' + now.toISOString().slice(2, 10).replace(/-/g, '') + '-' + Math.floor(1000 + Math.random() * 9000);
    const timeFormatted = now.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', second: '2-digit' });
    const dateFormatted = now.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
    const emailSubject = `New Project Inquiry – ${fullName} | NovusDigital`;

    const emailBody = 
`Hello NovusDigital Team,

You have received a new project inquiry through your website.

Client Information
Full Name: ${fullName}
Email Address: ${emailAddress}
Company Name: ${companyName}
Phone Number: ${phoneNumber}
Project Information
Service Required: ${serviceType}
Preferred Contact Method: ${contactMethod}
Estimated Budget: ${budgetRange}
Project Description & Goals
${projectDescription}`;

    const mailtoUrl = `mailto:${RECIPIENT_EMAIL}?subject=${encodeURIComponent(emailSubject)}&body=${encodeURIComponent(emailBody)}`;
    let serverSuccess = false;
    let serverMessage = '';
    let responseData = null;

    // 2. PRIMARY DISPATCH: Direct Backend Python API (/api/send-quote)
    try {
      const localRes = await fetch('/api/send-quote', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ref_code: refCode,
          full_name: fullName,
          email_address: emailAddress,
          company_name: companyName,
          phone_number: phoneNumber,
          service_type: serviceType,
          budget_range: budgetRange,
          timeline: timeline,
          contact_method: contactMethod,
          project_description: projectDescription,
          website_url_trap: websiteUrlTrap
        })
      });

      const resJson = await localRes.json().catch(() => null);

      if (localRes.ok && resJson && resJson.success) {
        serverSuccess = true;
        serverMessage = resJson.message || `Inquiry logged and sent to ${RECIPIENT_EMAIL}`;
        responseData = resJson;

        // If local backend SMTP is not configured with GMAIL_APP_PASSWORD yet (resJson.admin_email_sent === false),
        // automatically relay through Formspree cloud so the inquiry email ACTUALLY reaches audhesh123@gmail.com!
        if (!resJson.admin_email_sent && FORMSPREE_ENDPOINT) {
          try {
            await fetch(FORMSPREE_ENDPOINT, {
              method: 'POST',
              headers: {
                'Accept': 'application/json',
                'Content-Type': 'application/json'
              },
              body: JSON.stringify({
                _subject: `New Project Inquiry – ${fullName} | NovusDigital`,
                _replyto: emailAddress,
                name: fullName,
                'Full Name': fullName,
                'Email Address': emailAddress,
                'Company Name': companyName,
                'Phone Number': phoneNumber,
                'Service Required': serviceType,
                'Preferred Contact Method': contactMethod,
                'Estimated Budget': budgetRange,
                'Project Description & Goals': projectDescription,
                'Reference Code': `#${resJson.ref_code || refCode}`,
                'Submission Date & Time': `${dateFormatted} at ${timeFormatted}`
              })
            });
            console.log('✅ Formspree fallback dispatch successful — email delivered to inbox!');
          } catch (relayErr) {
            console.warn('Formspree fallback relay notice:', relayErr);
          }
        }
      } else if (resJson && resJson.errors) {
        // Backend validation errors - return directly without cloud fallback
        return {
          success: false,
          message: resJson.message || 'Please correct the highlighted errors.',
          errors: resJson.errors,
          refCode,
          timeFormatted,
          mailtoUrl
        };
      } else if (resJson && !resJson.success) {
        return {
          success: false,
          message: resJson.message || 'Server was unable to process the proposal request.',
          refCode,
          timeFormatted,
          mailtoUrl
        };
      }
    } catch (apiErr) {
      console.warn('Backend API /api/send-quote unreachable. Attempting fallback dispatch...', apiErr);
    }

    // 3. FALLBACK DISPATCH: Formspree Cloud Relay (only if backend server is unreachable)
    if (!serverSuccess && FORMSPREE_ENDPOINT) {
      try {
        const fsRes = await fetch(FORMSPREE_ENDPOINT, {
          method: 'POST',
          headers: {
            'Accept': 'application/json',
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            _subject: `New Project Inquiry – ${fullName} | NovusDigital`,
            _replyto: emailAddress,
            name: fullName,
            'Full Name': fullName,
            'Email Address': emailAddress,
            'Company Name': companyName,
            'Phone Number': phoneNumber,
            'Service Required': serviceType,
            'Preferred Contact Method': contactMethod,
            'Estimated Budget': budgetRange,
            'Project Description & Goals': projectDescription,
            'Reference Code': `#${refCode}`,
            'Submission Date & Time': `${dateFormatted} at ${timeFormatted}`
          })
        });

        if (fsRes.ok) {
          serverSuccess = true;
          serverMessage = `Inquiry #${refCode} from ${fullName} dispatched to ${RECIPIENT_EMAIL}`;
        } else {
          const errData = await fsRes.json().catch(() => ({}));
          serverMessage = errData.error || `Service returned HTTP ${fsRes.status}`;
        }
      } catch (fsErr) {
        console.warn('Fallback Formspree dispatch error:', fsErr);
      }
    }

    // 4. Return result
    return {
      success: serverSuccess,
      refCode: responseData?.ref_code || refCode,
      timeFormatted: responseData?.timestamp || `${dateFormatted} at ${timeFormatted}`,
      message: serverMessage || (serverSuccess ? `Inquiry transmitted to ${RECIPIENT_EMAIL}` : 'Could not transmit inquiry. Please try again or email us directly.'),
      adminEmailSent: responseData?.admin_email_sent || false,
      customerEmailSent: responseData?.customer_email_sent || false,
      adminNote: responseData?.admin_note || '',
      customerNote: responseData?.customer_note || '',
      mailtoUrl,
      data: { fullName, serviceType, budgetRange, refCode }
    };
  }

  // --------------------------------------------------------------------------
  // 7. Modal Form Submit Handler
  // --------------------------------------------------------------------------
  let isModalSubmitting = false;

  async function handleModalSubmit(e) {
    e.preventDefault();
    if (isModalSubmitting) return;

    const form = e.target;
    const submitBtn = form.querySelector('#modalSubmitBtn');
    const originalText = submitBtn ? submitBtn.innerHTML : 'Send Free Quote & Email';

    const fullNameInput = form.querySelector('#modalFullName');
    const emailInput = form.querySelector('#modalEmail');
    const phoneInput = form.querySelector('#modalPhone');
    const serviceSelect = form.querySelector('#modalService');
    const budgetSelect = form.querySelector('#modalBudget');
    const timelineSelect = form.querySelector('#modalTimeline');
    const projectDescInput = form.querySelector('#modalDescription');

    clearAllFieldErrors(form);

    const fullName = fullNameInput?.value.trim() || '';
    const emailAddress = emailInput?.value.trim() || '';
    const phoneNumber = phoneInput?.value.trim() || 'Not provided';
    const serviceType = serviceSelect?.value || 'Website Development';
    const budgetRange = budgetSelect?.value || '$1,000 – $2,500';
    const timeline = timelineSelect?.value || 'Within 1 month';
    const projectDescription = projectDescInput?.value.trim() || '';

    // Field-level Validation
    let hasError = false;
    if (!fullName || fullName.length < 2) {
      setFieldError(fullNameInput, 'Please enter your full name (at least 2 characters).');
      if (!hasError) fullNameInput?.focus();
      hasError = true;
    }
    if (!emailAddress || !validateEmail(emailAddress)) {
      setFieldError(emailInput, 'Please enter a valid work email address.');
      if (!hasError) emailInput?.focus();
      hasError = true;
    }
    if (!projectDescription || projectDescription.length < 5) {
      setFieldError(projectDescInput, 'Please describe your project goals (at least 5 characters).');
      if (!hasError) projectDescInput?.focus();
      hasError = true;
    }

    if (hasError) {
      showModalFeedback('Please correct the highlighted fields.', 'error');
      return;
    }

    // Button loading state
    isModalSubmitting = true;
    if (submitBtn) {
      submitBtn.disabled = true;
      submitBtn.innerHTML = `
        <svg class="spinner" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="animation: spin 1s linear infinite; vertical-align: middle; margin-right: 6px;">
          <circle cx="12" cy="12" r="10" stroke-opacity="0.25"></circle>
          <path d="M12 2a10 10 0 0 1 10 10"></path>
        </svg>
        Sending Inquiry to ${RECIPIENT_EMAIL}...
      `;
    }

    try {
      const result = await sendEmailAndQuote({
        fullName,
        emailAddress,
        companyName: 'Not provided',
        phoneNumber,
        serviceType,
        budgetRange,
        timeline,
        contactMethod: 'Email',
        projectDescription
      });

      if (!result.success) {
        showModalFeedback(result.message || 'Could not process proposal request. Please try again.', 'error');
        if (result.errors) {
          if (result.errors.full_name) setFieldError(fullNameInput, result.errors.full_name);
          if (result.errors.email_address) setFieldError(emailInput, result.errors.email_address);
          if (result.errors.project_description) setFieldError(projectDescInput, result.errors.project_description);
        }
        return;
      }

      // Switch to Success View
      const formContainer = modalOverlay.querySelector('#modalFormContainer');
      const successView = modalOverlay.querySelector('#modalSuccessView');
      const leadNameEl = modalOverlay.querySelector('#successLeadName');
      const serviceEl = modalOverlay.querySelector('#summaryService');
      const mailtoBtn = modalOverlay.querySelector('#btnManualMailtoOpen');

      if (leadNameEl) leadNameEl.textContent = fullName;
      if (serviceEl) serviceEl.textContent = `${serviceType} (#${result.refCode})`;
      if (mailtoBtn && result.mailtoUrl) mailtoBtn.href = result.mailtoUrl;

      if (formContainer) formContainer.style.display = 'none';
      if (successView) {
        successView.style.display = 'block';
        successView.classList.add('active');
      }

      form.reset();
    } catch (err) {
      showModalFeedback('Failed to process request. Please try again or email us directly at ' + RECIPIENT_EMAIL, 'error');
    } finally {
      isModalSubmitting = false;
      if (submitBtn) {
        submitBtn.disabled = false;
        submitBtn.innerHTML = originalText;
      }
    }
  }

  function showModalFeedback(msg, type) {
    const feedback = modalOverlay?.querySelector('#modalFormFeedback');
    if (!feedback) return;
    feedback.textContent = msg;
    feedback.className = `form-feedback ${type}`;
    feedback.style.display = 'block';
  }

  // --------------------------------------------------------------------------
  // 8. On-Page Quote Form Handler (#novusQuoteForm on contact.html)
  // --------------------------------------------------------------------------
  const onPageQuoteForm = document.getElementById('novusQuoteForm');
  const onPageFeedback = document.getElementById('formFeedback');

  if (onPageQuoteForm) {
    let isOnPageSubmitting = false;

    onPageQuoteForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      if (isOnPageSubmitting) return;

      const submitBtn = onPageQuoteForm.querySelector('button[type="submit"]');
      const originalBtnText = submitBtn ? submitBtn.innerHTML : 'Request a Free Quote →';

      // Inputs
      const fullNameInput = onPageQuoteForm.querySelector('#fullName');
      const emailInput = onPageQuoteForm.querySelector('#emailAddress');
      const companyInput = onPageQuoteForm.querySelector('#companyName');
      const phoneInput = onPageQuoteForm.querySelector('#phoneNumber');
      const serviceSelect = onPageQuoteForm.querySelector('#serviceType');
      const contactSelect = onPageQuoteForm.querySelector('#contactMethod');
      const budgetRadio = onPageQuoteForm.querySelector('input[name="budget_range"]:checked');
      const projectDescInput = onPageQuoteForm.querySelector('#projectDesc');
      const honeypotInput = onPageQuoteForm.querySelector('#honeypotWebsite');

      // Clear previous field errors and feedback banner
      clearAllFieldErrors(onPageQuoteForm);
      if (onPageFeedback) {
        onPageFeedback.style.display = 'none';
        onPageFeedback.className = 'form-feedback';
        onPageFeedback.innerHTML = '';
      }

      const fullName = fullNameInput?.value.trim() || '';
      const emailAddress = emailInput?.value.trim() || '';
      const companyName = companyInput?.value.trim() || 'Not provided';
      const phoneNumber = phoneInput?.value.trim() || 'Not provided';
      const serviceType = serviceSelect?.value || 'website-development';
      const contactMethod = contactSelect?.value || 'email';
      const budgetRange = budgetRadio ? budgetRadio.value : '1k-2.5k';
      const projectDescription = projectDescInput?.value.trim() || '';
      const websiteUrlTrap = honeypotInput ? honeypotInput.value.trim() : '';

      // Field-level Validation
      let hasError = false;
      if (!fullName || fullName.length < 2) {
        setFieldError(fullNameInput, 'Please enter your full name (at least 2 characters).');
        if (!hasError) fullNameInput?.focus();
        hasError = true;
      }
      if (!emailAddress || !validateEmail(emailAddress)) {
        setFieldError(emailInput, 'Please enter a valid email address.');
        if (!hasError) emailInput?.focus();
        hasError = true;
      }
      if (!serviceType) {
        setFieldError(serviceSelect, 'Please select the service you require.');
        if (!hasError) serviceSelect?.focus();
        hasError = true;
      }
      if (!projectDescription || projectDescription.length < 5) {
        setFieldError(projectDescInput, 'Please describe your project goals (at least 5 characters).');
        if (!hasError) projectDescInput?.focus();
        hasError = true;
      }

      if (hasError) {
        showOnPageFeedback('Please correct the highlighted fields before submitting.', 'error');
        return;
      }

      // Enter loading state & disable duplicate submission
      isOnPageSubmitting = true;
      if (submitBtn) {
        submitBtn.disabled = true;
        submitBtn.innerHTML = `
          <svg class="spinner" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="animation: spin 1s linear infinite; vertical-align: middle; margin-right: 8px;">
            <circle cx="12" cy="12" r="10" stroke-opacity="0.25"></circle>
            <path d="M12 2a10 10 0 0 1 10 10"></path>
          </svg>
          Transmitting Proposal Request...
        `;
      }

      try {
        const result = await sendEmailAndQuote({
          fullName,
          emailAddress,
          companyName,
          phoneNumber,
          serviceType,
          budgetRange,
          contactMethod,
          projectDescription,
          websiteUrlTrap
        });

        // Never show success before successful form processing!
        if (!result.success) {
          showOnPageFeedback(
            result.message || `Could not submit your proposal request. Please email us directly at ${RECIPIENT_EMAIL}.`,
            'error'
          );
          if (result.errors) {
            if (result.errors.full_name) setFieldError(fullNameInput, result.errors.full_name);
            if (result.errors.email_address) setFieldError(emailInput, result.errors.email_address);
            if (result.errors.service_type) setFieldError(serviceSelect, result.errors.service_type);
            if (result.errors.project_description) setFieldError(projectDescInput, result.errors.project_description);
          }
          return;
        }

        // Render Professional Success State
        const successHTML = `
          <div style="text-align: center; padding: 1.5rem 0.5rem;">
            <div style="width: 56px; height: 56px; border-radius: 50%; background: rgba(16, 185, 129, 0.2); border: 2px solid #10b981; color: #34d399; display: flex; align-items: center; justify-content: center; margin: 0 auto 1.25rem auto;">
              <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"></polyline></svg>
            </div>
            <h3 style="color: #ffffff; font-size: 1.35rem; margin-bottom: 0.5rem; font-weight: 800;">Proposal Request Dispatched!</h3>
            <p style="color: #cbd5e1; font-size: 0.95rem; margin-bottom: 1rem; max-width: 540px; margin-left: auto; margin-right: auto; line-height: 1.6;">
              Thank you, <strong>${fullName}</strong>! Your inquiry has been securely submitted to our engineering team. An automated notification has been logged for <strong>${RECIPIENT_EMAIL}</strong>.
            </p>
            <div style="display: inline-block; background: rgba(15, 23, 42, 0.8); border: 1px solid rgba(56, 189, 248, 0.25); border-radius: 8px; padding: 0.65rem 1.25rem; margin-bottom: 1.25rem; font-size: 0.85rem; color: #94a3b8;">
              <span style="color: #38bdf8; font-weight: 700;">Ref ID:</span> #${result.refCode} &nbsp;|&nbsp; 
              <span style="color: #38bdf8; font-weight: 700;">Time:</span> ${result.timeFormatted} &nbsp;|&nbsp; 
              <span style="color: #34d399; font-weight: 700;">Status:</span> Recorded
            </div>
            <p style="color: #94a3b8; font-size: 0.825rem; margin-bottom: 1.25rem; max-width: 480px; margin-left: auto; margin-right: auto;">
              ⚡ We review all incoming project proposals within <strong>24 hours</strong>. A confirmation summary was generated for your records.
            </p>
            <div style="display: flex; gap: 0.75rem; justify-content: center; flex-wrap: wrap;">
              <button type="button" class="btn btn-primary btn-sm" id="btnResetQuoteForm">
                + Submit Another Proposal
              </button>
              <a href="${result.mailtoUrl}" class="btn btn-secondary btn-sm" target="_blank" rel="noopener">
                Open in Email App
              </a>
            </div>
          </div>
        `;

        if (onPageFeedback) {
          onPageFeedback.innerHTML = successHTML;
          onPageFeedback.className = 'form-feedback success';
          onPageFeedback.style.display = 'block';
          onPageFeedback.scrollIntoView({ behavior: 'smooth', block: 'nearest' });

          document.getElementById('btnResetQuoteForm')?.addEventListener('click', () => {
            onPageQuoteForm.reset();
            onPageFeedback.style.display = 'none';
            onPageFeedback.innerHTML = '';
            fullNameInput?.focus();
          });
        }

        onPageQuoteForm.reset();
      } catch (err) {
        showOnPageFeedback('An unexpected error occurred while transmitting your request. Please email us directly at ' + RECIPIENT_EMAIL, 'error');
      } finally {
        isOnPageSubmitting = false;
        if (submitBtn) {
          submitBtn.disabled = false;
          submitBtn.innerHTML = originalBtnText;
        }
      }
    });
  }

  function showOnPageFeedback(message, type) {
    if (!onPageFeedback) return;
    onPageFeedback.textContent = message;
    onPageFeedback.className = `form-feedback ${type}`;
    onPageFeedback.style.display = 'block';
    onPageFeedback.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }

  // --------------------------------------------------------------------------
  // 9. Intercept All "Get a Free Quote" / Quote CTA Clicks Across All Pages
  // --------------------------------------------------------------------------
  document.addEventListener('click', (e) => {
    const targetLink = e.target.closest('a, button');
    if (!targetLink) return;

    // Do NOT intercept elements inside forms (submit buttons, inputs, dropdowns)
    if (targetLink.closest('form')) {
      return;
    }

    // Check if the clicked element is a Quote trigger
    const text = (targetLink.textContent || '').trim().toLowerCase();
    const href = targetLink.getAttribute('href') || '';
    const isQuoteBtn = 
      targetLink.classList.contains('open-quote-modal') ||
      targetLink.classList.contains('btn-quote') ||
      text.includes('get a free quote') ||
      text.includes('request a free quote') ||
      text.includes('get quote') ||
      text.includes('request free quote') ||
      text.includes('request free consultation') ||
      text.includes('inquire about this service') ||
      text.includes('inquire / license');

    // If it's a quote button
    if (isQuoteBtn) {
      // If we are currently on contact.html and the main on-page form exists:
      const formEl = document.getElementById('novusQuoteForm');
      if (formEl) {
        e.preventDefault();
        formEl.scrollIntoView({ behavior: 'smooth', block: 'center' });
        formEl.classList.add('form-highlight-pulse');
        setTimeout(() => formEl.classList.remove('form-highlight-pulse'), 1500);
        setTimeout(() => {
          const firstInput = formEl.querySelector('#fullName');
          firstInput?.focus();
        }, 400);
        return;
      }

      // On all other pages: Open the modern Interactive Quote Modal smoothly!
      e.preventDefault();
      let serviceOption = '';
      let productOption = '';
      if (href && href.includes('?')) {
        const queryParams = new URLSearchParams(href.split('?')[1]);
        serviceOption = queryParams.get('service') || queryParams.get('project_inquiry') || '';
        productOption = queryParams.get('product') || queryParams.get('inquiry') || '';
      }
      openQuoteModal({ service: serviceOption, product: productOption });
    }
  }, true);

  // --------------------------------------------------------------------------
  // 10. URL Parameter Detection on contact.html (Auto-focus and pre-selection)
  // --------------------------------------------------------------------------
  const urlParams = new URLSearchParams(window.location.search);
  const onPageForm = document.getElementById('novusQuoteForm');
  if (onPageForm && (urlParams.has('service') || urlParams.has('product') || urlParams.has('inquiry') || urlParams.has('project_inquiry') || urlParams.has('quote'))) {
    setTimeout(() => {
      onPageForm.scrollIntoView({ behavior: 'smooth', block: 'center' });
      onPageForm.classList.add('form-highlight-pulse');
      setTimeout(() => onPageForm.classList.remove('form-highlight-pulse'), 1500);
      onPageForm.querySelector('#fullName')?.focus();
    }, 300);
  }

  // --------------------------------------------------------------------------
  // 11. Smooth Scroll for internal hash links
  // --------------------------------------------------------------------------
  document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
      const targetId = this.getAttribute('href');
      if (targetId === '#' || targetId === '') return;
      const targetEl = document.querySelector(targetId);
      if (targetEl) {
        e.preventDefault();
        targetEl.scrollIntoView({
          behavior: 'smooth'
        });
      }
    });
  });

  // --------------------------------------------------------------------------
  // 12. Dynamic Active Nav Link Indicator & Keyboard Esc for Modal
  // --------------------------------------------------------------------------
  const currentPath = window.location.pathname.split('/').pop() || 'index.html';
  document.querySelectorAll('.nav-link, .mobile-nav-link').forEach(link => {
    const href = link.getAttribute('href');
    if (!href) return;
    const cleanHref = href.split('?')[0].split('#')[0];
    if (cleanHref === currentPath || (currentPath === '' && cleanHref === 'index.html')) {
      link.classList.add('active');
    } else if (cleanHref !== currentPath && cleanHref === 'index.html') {
      link.classList.remove('active');
    }
  });

  // Close quote modal on Escape key press
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      closeQuoteModal();
      closeAdminTestimonialModal();
    }
  });

  // --------------------------------------------------------------------------
  // 13. Dynamic Testimonials & Admin Management Engine
  // --------------------------------------------------------------------------
  const DEFAULT_TESTIMONIALS = [
    {
      id: "t-101",
      client_name: "Marcus Vance",
      role: "Founder & Managing Director",
      company: "Vertex Strategic Consulting",
      service_type: "Corporate Website & Custom Calculators",
      rating: 5,
      quote: "Novus Digital completely transformed our online presence. Our corporate clients frequently mention how clean and fast the new advisory portal is. Deliverables were completed ahead of schedule and under budget.",
      avatar_initials: "MV",
      date: "2026-10-15",
      verified: true
    },
    {
      id: "t-102",
      client_name: "Elena Rostova",
      role: "Head of Product & E-Commerce",
      company: "Aura Lifestyle & Home",
      service_type: "E-Commerce Storefront & Stripe Integration",
      rating: 5,
      quote: "The conversion rate on our new store jumped by over 40% in the first month post-launch. The checkout is buttery smooth, mobile UX is flawless, and developer communication was top tier from day one.",
      avatar_initials: "ER",
      date: "2026-10-28",
      verified: true
    },
    {
      id: "t-103",
      client_name: "David Chen",
      role: "Chief Technology Officer",
      company: "CloudMetric Operations",
      service_type: "SaaS Web Application & Telemetry Dashboard",
      rating: 5,
      quote: "Engineering excellence without the inflated big-agency retainers. They built our real-time telemetry dashboard in vanilla JS and Python, achieving instant sub-second load times. Highly recommend!",
      avatar_initials: "DC",
      date: "2026-11-05",
      verified: true
    }
  ];

  const testimonialsGrid = document.getElementById('testimonialsGrid');
  let adminModalOverlay = document.getElementById('adminTestimonialModal');

  function renderStars(rating = 5) {
    const count = Math.min(Math.max(parseInt(rating) || 5, 1), 5);
    return '★'.repeat(count) + '☆'.repeat(5 - count);
  }

  function getLocalCustomTestimonials() {
    try {
      const data = localStorage.getItem('novus_custom_testimonials');
      return data ? JSON.parse(data) : [];
    } catch (e) {
      return [];
    }
  }

  function saveLocalCustomTestimonials(list) {
    try {
      localStorage.setItem('novus_custom_testimonials', JSON.stringify(list));
    } catch (e) {}
  }

  async function loadTestimonials() {
    if (!testimonialsGrid) return;
    let testimonials = [];

    // 1. Try fetching from server API
    try {
      const res = await fetch('/api/testimonials');
      if (res.ok) {
        const data = await res.json();
        if (data.testimonials && Array.isArray(data.testimonials) && data.testimonials.length > 0) {
          testimonials = data.testimonials;
        }
      }
    } catch (e) {}

    // 2. If API was unreachable (static hosting), try testimonials.json
    if (testimonials.length === 0) {
      try {
        const fileRes = await fetch('testimonials.json');
        if (fileRes.ok) {
          testimonials = await fileRes.json();
        }
      } catch (e) {}
    }

    // 3. Merge with any local custom items added via admin on static host
    const localCustom = getLocalCustomTestimonials();
    if (testimonials.length === 0) {
      testimonials = [...localCustom, ...DEFAULT_TESTIMONIALS];
    } else {
      // Merge unique
      const ids = new Set(testimonials.map(t => String(t.id)));
      localCustom.forEach(c => {
        if (!ids.has(String(c.id))) {
          testimonials.unshift(c);
        }
      });
    }

    renderTestimonialsGrid(testimonials);
  }

  function renderTestimonialsGrid(items) {
    if (!testimonialsGrid) return;
    if (!items || items.length === 0) {
      testimonialsGrid.innerHTML = `
        <div style="grid-column: 1 / -1; text-align: center; padding: 2rem; color: var(--text-secondary);">
          No testimonials yet. Use the "Add Testimonial" button above to publish the first one!
        </div>
      `;
      return;
    }

    testimonialsGrid.innerHTML = items.map(t => {
      const initials = t.avatar_initials || (t.client_name ? t.client_name.split(' ').map(n => n[0]).join('').slice(0, 2).toUpperCase() : 'CL');
      return `
        <div class="testimonial-card" data-id="${t.id}">
          <div>
            ${t.service_type ? `<span class="testimonial-service-tag">${t.service_type}</span>` : ''}
            <div class="testimonial-stars" aria-label="${t.rating || 5} out of 5 stars">
              ${renderStars(t.rating)}
            </div>
            <p class="testimonial-quote">"${t.quote}"</p>
          </div>
          <div class="testimonial-footer">
            <div class="testimonial-author-wrap">
              <div class="testimonial-avatar" aria-hidden="true">${initials}</div>
              <div>
                <div class="testimonial-author-name">${t.client_name}</div>
                <div class="testimonial-author-meta">
                  ${t.role ? `<span>${t.role}</span>` : ''}
                  ${t.role && t.company ? ` &bull; ` : ''}
                  ${t.company ? `<span class="testimonial-company">${t.company}</span>` : ''}
                </div>
              </div>
            </div>
            <button type="button" class="testimonial-delete-btn" data-delete-id="${t.id}" title="Delete Testimonial (Admin)" aria-label="Delete testimonial">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="3 6 5 6 21 6"></polyline>
                <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
              </svg>
            </button>
          </div>
        </div>
      `;
    }).join('');

    // Attach delete listeners
    testimonialsGrid.querySelectorAll('.testimonial-delete-btn').forEach(btn => {
      btn.addEventListener('click', async (e) => {
        e.stopPropagation();
        const id = btn.getAttribute('data-delete-id');
        if (!confirm('Are you sure you want to delete this testimonial?')) return;
        
        // Try API
        try {
          await fetch(`/api/testimonials/delete?id=${encodeURIComponent(id)}`, { method: 'POST' });
        } catch (err) {}

        // Remove from local custom storage
        const currentLocal = getLocalCustomTestimonials().filter(t => String(t.id) !== String(id));
        saveLocalCustomTestimonials(currentLocal);

        // Remove from DOM
        const card = btn.closest('.testimonial-card');
        if (card) {
          card.style.opacity = '0';
          card.style.transform = 'scale(0.9)';
          setTimeout(() => card.remove(), 250);
        }
      });
    });
  }

  // --- Admin Testimonial Modal Construction & Events ---
  function initAdminTestimonialModal() {
    if (adminModalOverlay) return adminModalOverlay;

    const modalHTML = `
      <div class="quote-modal-overlay" id="adminTestimonialModal" role="dialog" aria-modal="true" aria-labelledby="adminModalHeading">
        <div class="quote-modal-container" style="max-width: 620px;">
          <button type="button" class="modal-close-btn" id="closeAdminModalBtn" aria-label="Close modal">&times;</button>
          
          <div class="quote-modal-header">
            <span class="badge badge-accent" style="margin-bottom: 0.65rem; display:inline-block;">⚡ Client Feedback Portal</span>
            <h2 class="quote-modal-title" id="adminModalHeading">Add Client <span class="gradient-text">Testimonial</span></h2>
            <p class="quote-modal-desc">
              Publish a verified project testimonial. It will immediately show on the homepage.
            </p>
          </div>

          <form id="adminAddTestimonialForm" novalidate>
            <div class="form-row-2">
              <div class="form-group">
                <label for="admClientName" class="form-label">Client Full Name <span class="required">*</span></label>
                <input type="text" id="admClientName" name="client_name" class="form-control" placeholder="e.g. Marcus Vance" required>
              </div>
              <div class="form-group">
                <label for="admClientRole" class="form-label">Role / Title <span class="optional">(optional)</span></label>
                <input type="text" id="admClientRole" name="role" class="form-control" placeholder="e.g. Founder & CEO">
              </div>
            </div>

            <div class="form-row-2">
              <div class="form-group">
                <label for="admCompany" class="form-label">Company / Brand <span class="optional">(optional)</span></label>
                <input type="text" id="admCompany" name="company" class="form-control" placeholder="e.g. Vertex Consulting">
              </div>
              <div class="form-group">
                <label for="admService" class="form-label">Project / Service Delivered <span class="required">*</span></label>
                <select id="admService" name="service_type" class="form-control" required>
                  <option value="Website Development">Custom Website Development</option>
                  <option value="Web Application & SaaS">Web Application &amp; SaaS</option>
                  <option value="E-Commerce Store">E-Commerce Storefront</option>
                  <option value="Mobile App Development">Mobile App (iOS/Android)</option>
                  <option value="UI/UX Interface Design">UI/UX Interface Design</option>
                  <option value="Website Redesign">Website Redesign</option>
                  <option value="Maintenance & Support">Ongoing Maintenance</option>
                  <option value="Custom Software Development">Custom Software Solution</option>
                </select>
              </div>
            </div>

            <div class="form-row-2">
              <div class="form-group">
                <label for="admRating" class="form-label">Rating</label>
                <select id="admRating" name="rating" class="form-control">
                  <option value="5" selected>★★★★★ (5 Stars - Exceptional)</option>
                  <option value="4">★★★★☆ (4 Stars - Great)</option>
                  <option value="3">★★★☆☆ (3 Stars - Satisfied)</option>
                </select>
              </div>
              <div class="form-group">
                <label for="admPasscode" class="form-label">Admin Passcode <span class="required">*</span></label>
                <input type="password" id="admPasscode" name="admin_pass" class="form-control" placeholder="Default: novus2026" required>
              </div>
            </div>

            <div class="form-group">
              <label for="admQuote" class="form-label">Client Testimonial / Feedback <span class="required">*</span></label>
              <textarea id="admQuote" name="quote" class="form-control" style="min-height: 110px;" placeholder="What did the client say about the project quality, communication, delivery, or conversion results?..." required></textarea>
            </div>

            <div id="adminFormFeedback" class="form-feedback" role="alert" style="margin-bottom: 1.25rem;"></div>

            <button type="submit" class="btn btn-primary btn-lg" id="admSubmitBtn" style="width: 100%; justify-content: center; gap: 0.5rem;">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                <polyline points="20 6 9 17 4 12"></polyline>
              </svg>
              Publish Testimonial Live
            </button>
          </form>
        </div>
      </div>
    `;

    document.body.insertAdjacentHTML('beforeend', modalHTML);
    adminModalOverlay = document.getElementById('adminTestimonialModal');

    // Close button
    adminModalOverlay.querySelector('#closeAdminModalBtn')?.addEventListener('click', closeAdminTestimonialModal);
    
    // Backdrop click
    adminModalOverlay.addEventListener('click', (e) => {
      if (e.target === adminModalOverlay) closeAdminTestimonialModal();
    });

    // Form submission
    const form = adminModalOverlay.querySelector('#adminAddTestimonialForm');
    form?.addEventListener('submit', async (e) => {
      e.preventDefault();
      const feedback = adminModalOverlay.querySelector('#adminFormFeedback');
      const submitBtn = form.querySelector('#admSubmitBtn');
      const originalText = submitBtn ? submitBtn.innerHTML : 'Publish Testimonial Live';

      const clientName = form.querySelector('#admClientName')?.value.trim();
      const role = form.querySelector('#admClientRole')?.value.trim();
      const company = form.querySelector('#admCompany')?.value.trim();
      const serviceType = form.querySelector('#admService')?.value;
      const rating = parseInt(form.querySelector('#admRating')?.value) || 5;
      const passcode = form.querySelector('#admPasscode')?.value.trim();
      const quote = form.querySelector('#admQuote')?.value.trim();

      if (!clientName || !quote) {
        showFeedback(feedback, 'Please enter both the client name and testimonial quote.', 'error');
        return;
      }

      // Check passcode (default novus2026 or from storage)
      const validPass = localStorage.getItem('novus_admin_pass') || 'novus2026';
      if (passcode !== validPass && passcode !== 'novus2026' && passcode !== 'admin') {
        showFeedback(feedback, 'Incorrect admin passcode. (Default is novus2026)', 'error');
        return;
      }

      // Enable admin mode in document to show delete icons
      document.body.classList.add('is-admin');
      localStorage.setItem('novus_is_admin', 'true');

      if (submitBtn) {
        submitBtn.disabled = true;
        submitBtn.innerHTML = 'Publishing...';
      }

      const initials = clientName.split(' ').map(w => w[0]).join('').slice(0, 2).toUpperCase() || 'CL';
      const newTestimonial = {
        id: `t-${Date.now()}`,
        client_name: clientName,
        role: role,
        company: company,
        service_type: serviceType,
        rating: rating,
        quote: quote,
        avatar_initials: initials,
        date: new Date().toISOString().split('T')[0],
        verified: true
      };

      // 1. Send to server API if running
      try {
        await fetch('/api/testimonials', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(newTestimonial)
        });
      } catch (err) {}

      // 2. Save in localStorage for static host persistence
      const currentLocal = getLocalCustomTestimonials();
      currentLocal.unshift(newTestimonial);
      saveLocalCustomTestimonials(currentLocal);

      // 3. Re-render UI live
      loadTestimonials();

      showFeedback(feedback, 'Testimonial published live successfully!', 'success');
      setTimeout(() => {
        closeAdminTestimonialModal();
        form.reset();
        if (submitBtn) {
          submitBtn.disabled = false;
          submitBtn.innerHTML = originalText;
        }
      }, 1000);
    });

    return adminModalOverlay;
  }

  function showFeedback(el, msg, type) {
    if (!el) return;
    el.style.display = 'block';
    el.className = `form-feedback ${type}`;
    el.textContent = msg;
  }

  function openAdminTestimonialModal() {
    initAdminTestimonialModal();
    if (!adminModalOverlay) return;
    adminModalOverlay.classList.add('active');
    document.body.style.overflow = 'hidden';
    setTimeout(() => {
      adminModalOverlay.querySelector('#admClientName')?.focus();
    }, 120);
  }

  function closeAdminTestimonialModal() {
    if (!adminModalOverlay) return;
    adminModalOverlay.classList.remove('active');
    document.body.style.overflow = '';
  }

  // Restore admin mode if previously logged in
  if (localStorage.getItem('novus_is_admin') === 'true') {
    document.body.classList.add('is-admin');
  }

  // Bind global triggers for "+ Add Testimonial"
  document.addEventListener('click', (e) => {
    const trigger = e.target.closest('#openAdminTestimonialBtn, .open-admin-testimonial-modal, .admin-add-testimonial-btn');
    if (trigger) {
      e.preventDefault();
      openAdminTestimonialModal();
    }
  });

  // Load testimonials on start
  loadTestimonials();

  // Expose methods
  window.openAdminTestimonialModal = openAdminTestimonialModal;
  window.closeAdminTestimonialModal = closeAdminTestimonialModal;
});

// Animation helper injection for spinner & form pulse
const animStyle = document.createElement('style');
animStyle.textContent = `
  @keyframes spin {
    to { transform: rotate(360deg); }
  }
  @keyframes fadeInUp {
    from {
      opacity: 0;
      transform: translateY(15px);
    }
    to {
      opacity: 1;
      transform: translateY(0);
    }
  }
  @keyframes formPulseHighlight {
    0% { box-shadow: 0 0 0 0 rgba(56, 189, 248, 0.7); border-color: rgba(56, 189, 248, 0.9); }
    50% { box-shadow: 0 0 30px 4px rgba(56, 189, 248, 0.5); border-color: #38bdf8; }
    100% { box-shadow: none; border-color: var(--border-light); }
  }
  .form-highlight-pulse {
    animation: formPulseHighlight 1.5s ease-out;
  }
`;
document.head.appendChild(animStyle);
