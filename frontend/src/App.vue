<template>
  <div>
    <!-- Luxury Automotive Gradient Header -->
    <header class="site-header">
      <div class="header-inner">
        <div class="brand-wrap" @click="resetToInputWizard">
          <div class="brand-icon">ON</div>
          <div>
            <div class="brand-name">OtoNusantara Showroom</div>
            <div class="brand-tag">Konsultan Plafon Harga &amp; Rekomendasi Pembelian Mobil Indonesia</div>
          </div>
        </div>

        <nav class="header-nav">
          <button
            class="nav-link"
            :class="{ active: currentPage === 'intake' }"
            @click="currentPage = 'intake'"
          >
            1. Input Profil &amp; Lokasi
          </button>
          <button
            v-if="result"
            class="nav-link"
            :class="{ active: currentPage === 'result' }"
            @click="currentPage = 'result'"
          >
            2. Hasil Rekomendasi Mobil
          </button>
          <button
            class="nav-link"
            :class="{ active: currentPage === 'catalog' }"
            @click="currentPage = 'catalog'"
          >
            Showroom {{ catalog.length || 56 }} Mobil
          </button>
          <button
            class="nav-link"
            :class="{ active: currentPage === 'market' }"
            @click="openMarketInsights"
          >
            Tren Pasar 38 Provinsi
          </button>
        </nav>

        <div class="header-cta">
          <button
            v-if="currentPage === 'result'"
            class="btn-header-glass"
            @click="resetToInputWizard"
          >
            Ubah Data Profil
          </button>
          <button class="btn-header-glass" @click="isChatOpen = !isChatOpen">
            {{ isChatOpen ? 'Tutup Konsultan AI' : '💬 Tanya Konsultan AI' }}
          </button>
        </div>
      </div>
    </header>

    <!-- =================================================================== -->
    <!-- PAGE 1: STEP-BY-STEP INTAKE WIZARD (FIRST SCREEN ON ENTRY)          -->
    <!-- =================================================================== -->
    <main v-if="currentPage === 'intake'" class="intake-shell">
      <div class="intake-hero-banner">
        <span class="intake-eyebrow">Deteksi Keterjangkauan &amp; Rekomendasi Kendaraan</span>
        <h1 class="intake-title">Temukan Mobil yang Tepat Sesuai Profil, Lokasi &amp; Kemampuan Finansial Anda</h1>
        <p class="intake-desc">
          Masukkan data diri, daerah tempat tinggal di 38 provinsi Indonesia, dan rencana pembiayaan untuk mendeteksi plafon harga mobil paling ideal beserta visualisasi unitnya.
        </p>
      </div>

      <!-- 3-Step Indicator -->
      <div class="stepper-bar">
        <div
          class="step-pill"
          :class="{ current: wizardStep === 1, completed: wizardStep > 1 }"
          @click="wizardStep = 1"
        >
          <div class="step-num">1</div>
          <div>
            <div class="step-label-sub">Langkah 1</div>
            <div class="step-label-main">Data Diri &amp; Profesi</div>
          </div>
        </div>

        <div
          class="step-pill"
          :class="{ current: wizardStep === 2, completed: wizardStep > 2 }"
          @click="goToStep(2)"
        >
          <div class="step-num">2</div>
          <div>
            <div class="step-label-sub">Langkah 2</div>
            <div class="step-label-main">Lokasi &amp; Finansial</div>
          </div>
        </div>

        <div
          class="step-pill"
          :class="{ current: wizardStep === 3 }"
          @click="goToStep(3)"
        >
          <div class="step-num">3</div>
          <div>
            <div class="step-label-sub">Langkah 3</div>
            <div class="step-label-main">Preferensi &amp; Cicilan</div>
          </div>
        </div>
      </div>

      <!-- Main Wizard Form Card -->
      <div class="wizard-card">
        <div class="wizard-card-header">
          <div>
            <div class="wizard-card-title">
              <span v-if="wizardStep === 1">Data Diri &amp; Latar Belakang Pekerjaan</span>
              <span v-else-if="wizardStep === 2">Domisili Daerah (38 Provinsi) &amp; Pendapatan</span>
              <span v-else>Preferensi Kendaraan &amp; Rencana Pembiayaan</span>
            </div>
            <div class="wizard-card-subtitle">
              <span v-if="wizardStep === 1">Digunakan untuk memetakan segmen kebutuhan kendaraan harian atau keluarga.</span>
              <span v-else-if="wizardStep === 2">Menyesuaikan rekomendasi dengan harga OTR daerah, dealer terdekat, dan rasio DSR.</span>
              <span v-else>Menentukan tipe bodi mobil, transmisi, uang muka (DP), dan tenor kredit.</span>
            </div>
          </div>

          <div class="quick-fill-row">
            <span style="font-size: 0.75rem; color: var(--text-500); font-weight: 700;">Contoh Profil:</span>
            <button type="button" class="chip-btn" @click="fillSample('young')">Profesional Muda</button>
            <button type="button" class="chip-btn" @click="fillSample('family')">Keluarga Mapan</button>
            <button type="button" class="chip-btn" @click="fillSample('executive')">Eksekutif / Bisnis</button>
          </div>
        </div>

        <!-- STEP 1: PERSONAL DEMOGRAPHICS -->
        <div v-if="wizardStep === 1">
          <div class="field-group">
            <label class="field-label">Nama Lengkap Anda <span style="color: #dc2626;">*</span></label>
            <input
              v-model="form.customer_name"
              type="text"
              class="input-control"
              :style="nameError ? 'border-color: #dc2626;' : ''"
              placeholder="Contoh: Andi Pratama"
              @input="nameError = ''"
            />
            <div v-if="nameError" style="color: #dc2626; font-size: 0.8rem; margin-top: 0.35rem; font-weight: 600;">
              {{ nameError }}
            </div>
          </div>

          <div class="field-grid-2">
            <div>
              <label class="field-label">Usia Saat Ini (Tahun)</label>
              <input
                v-model.number="form.customer_age"
                type="number"
                min="21"
                max="65"
                class="input-control"
                placeholder="Contoh: 32"
              />
            </div>

            <div>
              <label class="field-label">Jenis Kelamin</label>
              <select v-model="form.gender" class="select-control">
                <option value="Male">Laki-laki</option>
                <option value="Female">Perempuan</option>
              </select>
            </div>
          </div>

          <div class="field-grid-2">
            <div>
              <label class="field-label">Status Pernikahan</label>
              <select v-model="form.marital_status" class="select-control">
                <option value="Married">Menikah (Keluarga)</option>
                <option value="Single">Lajang (Single)</option>
                <option value="Divorced">Cerai</option>
              </select>
            </div>

            <div>
              <label class="field-label">Pendidikan Terakhir</label>
              <select v-model="form.education_level" class="select-control">
                <option value="High School">SMA / Sederajat</option>
                <option value="Diploma">Diploma (D3/D4)</option>
                <option value="Bachelor">Sarjana (S1)</option>
                <option value="Master">Magister (S2)</option>
                <option value="Doctorate">Doktor (S3)</option>
              </select>
            </div>
          </div>

          <div class="field-group">
            <label class="field-label">Pekerjaan / Profesi Utama</label>
            <select v-model="form.occupation" class="select-control">
              <option v-for="occ in occupationOptions" :key="occ.value" :value="occ.value">
                {{ occ.label }}
              </option>
            </select>
          </div>

          <div class="wizard-actions">
            <span style="font-size: 0.8rem; color: var(--text-500); font-weight: 600;">Langkah 1 dari 3</span>
            <button type="button" class="btn-gradient-lg" @click="goToStep(2)">
              Lanjut ke Lokasi &amp; Finansial →
            </button>
          </div>
        </div>

        <!-- STEP 2: LOCATION (ALL 38 PROVINCES) & FINANCIAL CAPACITY -->
        <div v-if="wizardStep === 2">
          <div class="field-grid-2">
            <div>
              <label class="field-label">
                <span>Provinsi Domisili</span>
                <span class="field-badge-mono">38 Provinsi</span>
              </label>
              <select v-model="form.province" class="select-control" @change="onProvinceChange">
                <option v-for="prov in provinceList" :key="prov" :value="prov">
                  {{ prov }}
                </option>
              </select>
            </div>

            <div>
              <label class="field-label">Kota / Kabupaten</label>
              <select v-model="form.city" class="select-control">
                <option v-for="c in availableCities" :key="c" :value="c">
                  {{ c }}
                </option>
              </select>
            </div>
          </div>

          <div class="field-group">
            <label class="field-label">
              <span>Pendapatan Bulanan Bersih (Take-Home Pay)</span>
              <span class="field-badge-mono">{{ formatIDR(monthlyIncomeInput) }} / bulan</span>
            </label>
            <input
              v-model.number="monthlyIncomeInput"
              type="number"
              step="1000000"
              min="3500000"
              max="1000000000"
              class="input-control"
              @input="syncAnnualIncome"
            />
            <input
              v-model.number="monthlyIncomeInput"
              type="range"
              min="5000000"
              max="150000000"
              step="1000000"
              class="range-control"
              @input="syncAnnualIncome"
            />
            <div style="display: flex; justify-content: space-between; font-size: 0.78rem; color: var(--text-500); margin-top: 0.4rem;">
              <span>Setara Pendapatan Tahunan: <strong class="mono">{{ formatIDR(form.annual_income_idr) }}/tahun</strong></span>
              <span>Plafon Cicilan Aman (32%): <strong class="mono" style="color: #1D4ED8;">{{ formatIDR(monthlyIncomeInput * 0.32) }}/bln</strong></span>
            </div>
          </div>

          <div class="field-grid-2">
            <div>
              <label class="field-label">Tujuan Penggunaan Kendaraan</label>
              <select v-model="form.purchase_type" class="select-control">
                <option value="Family">Kendaraan Keluarga (Family)</option>
                <option value="Personal">Mobilitas Harian Pribadi (Personal)</option>
                <option value="Business">Operasional Usaha / Niaga (Business)</option>
              </select>
            </div>

            <div>
              <label class="field-label">Tukar Tambah Mobil Lama (Trade-In)?</label>
              <select v-model="form.trade_in" class="select-control">
                <option value="No">Tidak — Pembelian Mobil Baru</option>
                <option value="Yes">Ya — Tukar Tambah (+12% Daya Beli)</option>
              </select>
            </div>
          </div>

          <div class="wizard-actions">
            <button type="button" class="btn-secondary" @click="wizardStep = 1">
              ← Kembali
            </button>
            <button type="button" class="btn-gradient-lg" @click="wizardStep = 3">
              Lanjut ke Preferensi Mobil →
            </button>
          </div>
        </div>

        <!-- STEP 3: VEHICLE PREFERENCES & FINANCING SIMULATION -->
        <div v-if="wizardStep === 3">
          <div class="field-group">
            <label class="field-label">Pilih Tipe Bodi Mobil yang Diminati</label>
            <div class="choice-grid">
              <button
                v-for="b in bodyStyleChoices"
                :key="b.value"
                type="button"
                class="choice-tile"
                :class="{ selected: form.preferred_body_style === b.value }"
                @click="form.preferred_body_style = b.value"
              >
                <div class="choice-title">{{ b.title }}</div>
                <div class="choice-sub">{{ b.desc }}</div>
              </button>
            </div>
          </div>

          <div class="field-grid-2">
            <div>
              <label class="field-label">Preferensi Transmisi</label>
              <select v-model="form.preferred_transmission" class="select-control">
                <option value="Automatic">Otomatis (AT / CVT)</option>
                <option value="Manual">Manual (MT)</option>
                <option value="All">Semua Transmisi</option>
              </select>
            </div>

            <div>
              <label class="field-label">Jenis Penggerak Mesin / Listrik (EV)</label>
              <select v-model="form.preferred_powertrain" class="select-control">
                <option value="All">Semua Jenis Mesin (Bensin, Hybrid, Listrik)</option>
                <option value="ICE Petrol">Mesin Bensin (ICE Petrol)</option>
                <option value="HEV (Hybrid)">Mesin Hybrid (HEV)</option>
                <option value="BEV (Full Electric)">Mobil Listrik Murni (BEV / EV)</option>
                <option value="ICE Diesel">Mesin Diesel Turbo</option>
              </select>
            </div>
          </div>

          <div class="field-grid-2">
            <div>
              <label class="field-label">
                <span>Rencana Uang Muka (Down Payment)</span>
                <span class="field-badge-mono">{{ form.dp_percent }}% Harga OTR</span>
              </label>
              <input
                v-model.number="form.dp_percent"
                type="range"
                min="15"
                max="70"
                step="5"
                class="range-control"
              />
              <div style="display: flex; justify-content: space-between; font-size: 0.72rem; color: var(--text-400); margin-top: 0.25rem;">
                <span>DP Ringan 15%</span>
                <span>Standar 30%</span>
                <span>DP Besar 70%</span>
              </div>
            </div>

            <div>
              <label class="field-label">Tenor Masa Cicilan</label>
              <select v-model.number="form.tenor_months" class="select-control">
                <option :value="12">12 Bulan (1 Tahun)</option>
                <option :value="24">24 Bulan (2 Tahun)</option>
                <option :value="36">36 Bulan (3 Tahun — Populer)</option>
                <option :value="48">48 Bulan (4 Tahun)</option>
                <option :value="60">60 Bulan (5 Tahun)</option>
              </select>
            </div>
          </div>

          <div class="wizard-actions">
            <button type="button" class="btn-secondary" @click="wizardStep = 2">
              ← Kembali
            </button>
            <button type="button" class="btn-gradient-lg" :disabled="isLoading" @click="submitDetection">
              {{ isLoading ? 'Menganalisis Plafon Harga & Model...' : 'Lihat Hasil Deteksi Harga & Rekomendasi Mobil →' }}
            </button>
          </div>
        </div>
      </div>
    </main>

    <!-- =================================================================== -->
    <!-- PAGE 2: DETECTION RESULTS & RECOMMENDED VEHICLES WITH PICTURES      -->
    <!-- =================================================================== -->
    <main v-if="currentPage === 'result' && result" class="results-shell">
      <!-- Top Summary Strip -->
      <div class="profile-summary-bar">
        <div class="profile-tags">
          <span class="display-font" style="font-weight: 800; font-size: 0.96rem; margin-right: 0.35rem;">
            Analisis Personal untuk {{ result.customer_summary.customer_name }}:
          </span>
          <span class="profile-chip">{{ result.customer_summary.customer_age }} Tahun • {{ result.customer_summary.occupation }}</span>
          <span class="profile-chip">📍 {{ result.customer_summary.city }}, {{ result.customer_summary.province }}</span>
          <span class="profile-chip">Gaji: {{ formatIDR(result.customer_summary.monthly_income_idr) }}/bln</span>
          <span class="profile-chip" style="background: #DBEAFE; color: #1E40AF; border-color: #93C5FD;">
            🚗 Filter: {{ result.customer_summary.preferred_body_style === 'All' ? 'Semua Bodi' : result.customer_summary.preferred_body_style }} •
            {{ result.customer_summary.preferred_powertrain === 'All' ? 'Semua Mesin' : result.customer_summary.preferred_powertrain }} •
            {{ result.customer_summary.preferred_transmission === 'All' ? 'Semua Transmisi' : result.customer_summary.preferred_transmission }}
          </span>
          <span class="profile-chip">DP {{ result.price_detection.dp_percent }}% • Tenor {{ result.price_detection.tenor_months }} Bln</span>
        </div>
        <div style="display: flex; gap: 0.55rem;">
          <button class="chip-btn" @click="askAiAboutResult">
            💬 Diskusikan Hasil Ini dengan AI
          </button>
          <button class="chip-btn" @click="resetToInputWizard">
            ✎ Ubah Parameter Input
          </button>
        </div>
      </div>

      <!-- 4 Key Metric Cards -->
      <div class="metrics-banner">
        <div class="metric-box primary">
          <div class="metric-box-label">Plafon Harga Mobil Optimal Anda</div>
          <div class="metric-box-value">{{ formatIDR(result.price_detection.detected_optimal_price_idr) }}</div>
          <div class="metric-box-sub">
            Koridor Aman: {{ formatCompactIDR(result.price_detection.detected_min_price_idr) }} – {{ formatCompactIDR(result.price_detection.detected_max_price_idr) }}
          </div>
        </div>

        <div class="metric-box">
          <div class="metric-box-label">Mobil Paling Direkomendasikan (#1)</div>
          <div class="metric-box-value display-font">
            {{ result.best_recommendation.company }} {{ result.best_recommendation.model }}
          </div>
          <div class="metric-box-sub">
            Harga OTR: <strong class="mono">{{ formatIDR(result.best_recommendation.price_idr) }}</strong> ({{ result.best_recommendation.match_score }}% Kecocokan)
          </div>
        </div>

        <div class="metric-box">
          <div class="metric-box-label">Estimasi Angsuran &amp; Rasio DSR</div>
          <div class="metric-box-value" style="color: #1D4ED8;">{{ formatIDR(result.best_recommendation.monthly_installment_idr) }}/bln</div>
          <div class="metric-box-sub">
            Beban Gaji (DSR): <strong>{{ result.best_recommendation.dsr_percentage }}%</strong> ({{ result.best_recommendation.affordability_badge }})
          </div>
        </div>

        <div class="metric-box">
          <div class="metric-box-label">Segmen Konsumen &amp; Cara Bayar</div>
          <div class="metric-box-value display-font" style="font-size: 1.05rem;">
            {{ result.persona.tagline }}
          </div>
          <div class="metric-box-sub">
            Saran Skema: <strong>{{ result.recommended_payment_method }}</strong> (Bunga {{ result.price_detection.annual_interest_rate_pct }}% p.a.)
          </div>
        </div>
      </div>

      <!-- Main Split Section: #1 Vehicle Recommendation + Cash vs Credit Comparison -->
      <div class="split-grid">
        <!-- Left: Featured Vehicle Card with Real Photo -->
        <div class="surface-card">
          <div class="surface-header">
            <div class="surface-title">Unit Rekomendasi Utama Sesuai Plafon Harga &amp; Domisili</div>
            <span class="status-pill" :class="result.best_recommendation.badge_type">
              {{ result.best_recommendation.affordability_badge }}
            </span>
          </div>
          <div class="surface-body">
            <!-- Hero Car Visual + Title -->
            <div class="hero-car-showcase">
              <div class="hero-car-img-frame">
                <img
                  :src="getCarImageUrl(result.best_recommendation.model)"
                  :alt="result.best_recommendation.model"
                />
              </div>
              <div>
                <div class="display-font" style="font-size: 0.78rem; font-weight: 800; color: #2563EB; text-transform: uppercase; letter-spacing: 0.04em;">
                  {{ result.best_recommendation.company }} • Segmen {{ result.best_recommendation.brand_tier }}
                </div>
                <h2 class="display-font" style="font-size: 1.7rem; font-weight: 900; letter-spacing: -0.02em; margin-top: 0.1rem;">
                  {{ result.best_recommendation.company }} {{ result.best_recommendation.model }}
                </h2>
                <div style="font-size: 0.85rem; color: var(--text-500); margin: 0.25rem 0 0.75rem 0;">
                  {{ result.best_recommendation.body_style }} • Transmisi {{ result.best_recommendation.transmission }} • Mesin {{ result.best_recommendation.engine }} ({{ result.best_recommendation.powertrain_type }})
                </div>
                <div style="font-size: 0.74rem; color: var(--text-500);">Harga Resmi OTR</div>
                <div class="mono" style="font-size: 1.48rem; font-weight: 800; color: #1D4ED8;">
                  {{ formatIDR(result.best_recommendation.price_idr) }}
                </div>
              </div>
            </div>

            <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.85rem; background: linear-gradient(135deg, #F1F5F9 0%, #E0F2FE 100%); padding: 1rem; border-radius: 10px; border: 1px solid #BAE6FD; margin-bottom: 1.15rem;">
              <div>
                <div style="font-size: 0.74rem; color: var(--text-500); font-weight: 600;">Uang Muka (DP {{ result.price_detection.dp_percent }}%)</div>
                <div class="mono" style="font-size: 1.02rem; font-weight: 700; margin-top: 0.15rem;">
                  {{ formatIDR(result.best_recommendation.dp_idr) }}
                </div>
              </div>
              <div>
                <div style="font-size: 0.74rem; color: var(--text-500); font-weight: 600;">Pokok Pembiayaan</div>
                <div class="mono" style="font-size: 1.02rem; font-weight: 700; margin-top: 0.15rem;">
                  {{ formatIDR(result.best_recommendation.loan_principal_idr) }}
                </div>
              </div>
              <div>
                <div style="font-size: 0.74rem; color: var(--text-500); font-weight: 600;">Angsuran ({{ result.price_detection.tenor_months }} Bulan)</div>
                <div class="mono" style="font-size: 1.04rem; font-weight: 800; color: #1D4ED8; margin-top: 0.15rem;">
                  {{ formatIDR(result.best_recommendation.monthly_installment_idr) }}/bln
                </div>
              </div>
            </div>

            <!-- Regional Market Context for Selected City/Province -->
            <div v-if="result.regional_context" style="border-top: 1px solid #E2E8F0; padding-top: 1rem;">
              <div class="display-font" style="font-size: 0.84rem; font-weight: 800; margin-bottom: 0.45rem;">
                Informasi Pasar Daerah: {{ result.regional_context.city }}, {{ result.regional_context.province }}
              </div>
              <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem; font-size: 0.82rem; color: var(--text-700);">
                <div>• Jaringan Dealer: <strong>{{ result.regional_context.primary_dealer }}</strong></div>
                <div>• Rata-rata Harga Mobil Daerah: <strong class="mono">{{ formatIDR(result.regional_context.avg_vehicle_price_idr) }}</strong></div>
                <div>• Mobil Terpopuler Daerah: <strong>{{ result.regional_context.top_brand }} {{ result.regional_context.top_model }}</strong></div>
                <div>• Tren Pembelian Kredit Daerah: <strong class="mono">{{ (result.regional_context.credit_share * 100).toFixed(1) }}% Pembeli</strong></div>
              </div>
            </div>
          </div>
        </div>

        <!-- Right: Cash vs Credit Comparison & Best Recommendation -->
        <div v-if="cashVsCredit" class="surface-card">
          <div class="surface-header">
            <div class="surface-title">Perbandingan Tunai (Cash) vs Kredit</div>
            <span class="status-pill" :class="cashVsCredit.preferCash ? 'ideal' : 'moderate'" style="background: #DBEAFE; color: #1E40AF; border-color: #93C5FD;">
              Disarankan: {{ cashVsCredit.winnerLabel }}
            </span>
          </div>
          <div class="surface-body" style="display: flex; flex-direction: column; gap: 0.9rem;">
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 0.75rem;">
              <!-- Tunai (Cash) Box -->
              <div
                style="padding: 0.95rem; border-radius: 12px; border: 1.5px solid;"
                :style="cashVsCredit.preferCash ? 'background: linear-gradient(180deg, #ECFDF5 0%, #FFFFFF 100%); border-color: #10B981;' : 'background: #F8FAFC; border-color: #E2E8F0;'"
              >
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                  <span class="display-font" style="font-weight: 800; font-size: 0.92rem; color: #0F172A;">Tunai (Cash)</span>
                  <span v-if="cashVsCredit.preferCash" style="font-size: 0.68rem; font-weight: 800; background: #10B981; color: #FFFFFF; padding: 0.15rem 0.5rem; border-radius: 99px;">TERBAIK</span>
                </div>
                <div style="font-size: 0.74rem; color: var(--text-500);">Total Pembayaran</div>
                <div class="mono" style="font-size: 1.02rem; font-weight: 800; color: #0F172A; margin-bottom: 0.45rem;">
                  {{ formatIDR(cashVsCredit.cashTotal) }}
                </div>
                <div style="font-size: 0.76rem; color: #059669; font-weight: 700; margin-bottom: 0.35rem;">
                  ✓ Hemat Bunga: {{ formatIDR(cashVsCredit.totalInterest) }}
                </div>
                <div style="font-size: 0.75rem; color: var(--text-500); line-height: 1.4;">
                  Cicilan bulanan Rp 0 (DSR 0%), BPKB langsung aman tanpa tanggungan.
                </div>
              </div>

              <!-- Kredit Box -->
              <div
                style="padding: 0.95rem; border-radius: 12px; border: 1.5px solid;"
                :style="!cashVsCredit.preferCash ? 'background: linear-gradient(180deg, #EFF6FF 0%, #FFFFFF 100%); border-color: #2563EB;' : 'background: #F8FAFC; border-color: #E2E8F0;'"
              >
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                  <span class="display-font" style="font-weight: 800; font-size: 0.92rem; color: #0F172A;">Kredit ({{ result.price_detection.tenor_months }} Bln)</span>
                  <span v-if="!cashVsCredit.preferCash" style="font-size: 0.68rem; font-weight: 800; background: #2563EB; color: #FFFFFF; padding: 0.15rem 0.5rem; border-radius: 99px;">TERBAIK</span>
                </div>
                <div style="font-size: 0.74rem; color: var(--text-500);">DP + Total Cicilan</div>
                <div class="mono" style="font-size: 1.02rem; font-weight: 800; color: #1D4ED8; margin-bottom: 0.45rem;">
                  {{ formatIDR(cashVsCredit.creditTotal) }}
                </div>
                <div style="font-size: 0.76rem; color: var(--text-700); font-weight: 700; margin-bottom: 0.35rem;">
                  • Angsuran: {{ formatIDR(result.best_recommendation.monthly_installment_idr) }}/bln
                </div>
                <div style="font-size: 0.75rem; color: var(--text-500); line-height: 1.4;">
                  Beban gaji (DSR) {{ result.best_recommendation.dsr_percentage }}% • Bunga {{ result.price_detection.annual_interest_rate_pct }}%/thn.
                </div>
              </div>
            </div>

            <!-- Verdict & Recommendation Box -->
            <div style="padding: 1rem; background: linear-gradient(135deg, #0F1E3A 0%, #1E3A8A 100%); color: #FFFFFF; border-radius: 12px;">
              <div class="display-font" style="font-size: 0.76rem; font-weight: 800; color: #67E8F9; text-transform: uppercase; letter-spacing: 0.04em;">
                Rekomendasi Perbandingan Terbaik
              </div>
              <div class="display-font" style="font-size: 0.98rem; font-weight: 800; margin-top: 0.25rem;">
                {{ cashVsCredit.verdictTitle }}
              </div>
              <p style="font-size: 0.8rem; color: #E2E8F0; line-height: 1.5; margin-top: 0.35rem; margin-bottom: 0;">
                {{ cashVsCredit.verdictReason }}
              </p>
            </div>
          </div>
        </div>
      </div>

      <!-- Top 6 Vehicle Recommendations Grid WITH STUDIO VEHICLE PICTURES -->
      <div class="surface-card" style="margin-bottom: 1.5rem;">
        <div class="surface-header">
          <div class="surface-title">6 Pilihan Mobil Terbaik yang Sesuai dengan Plafon Harga Anda</div>
          <span class="profile-chip">Diurutkan Berdasarkan Tingkat Kecocokan &amp; Keamanan DSR</span>
        </div>
        <div class="surface-body">
          <div class="cars-grid-3">
            <div
              v-for="(car, idx) in result.top_recommendations"
              :key="car.id"
              class="car-item-card"
              :class="{ featured: idx === 0 }"
            >
              <!-- Studio Car Picture Banner -->
              <div class="car-card-media">
                <img :src="getCarImageUrl(car.model)" :alt="car.company + ' ' + car.model" />
                <div class="car-card-overlay-top">
                  <span class="rank-glass-pill">PILIHAN #{{ idx + 1 }} • {{ car.match_score }}% COCOK</span>
                  <span class="status-pill" :class="car.badge_type">DSR {{ car.dsr_percentage }}%</span>
                </div>
              </div>

              <!-- Card Details -->
              <div class="car-card-content">
                <div>
                  <div class="car-card-title-row">
                    <h3 class="car-card-name">{{ car.company }} {{ car.model }}</h3>
                  </div>
                  <div class="car-card-price">{{ formatIDR(car.price_idr) }}</div>
                  <div class="car-card-specs">
                    {{ car.body_style }} • {{ car.transmission }} • {{ car.engine }} ({{ car.brand_tier }})
                  </div>
                </div>

                <div class="car-card-footer">
                  <span>DP: <strong class="mono">{{ formatCompactIDR(car.dp_idr) }}</strong></span>
                  <span>Cicilan: <strong class="mono" style="color: #1D4ED8;">{{ formatCompactIDR(car.monthly_installment_idr) }}/bln</strong></span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Bottom Split: Tenor Comparison Table + SHAP Factors -->
      <div class="split-grid">
        <div class="surface-card">
          <div class="surface-header">
            <div class="surface-title">Tabel Perbandingan Tenor Cicilan ({{ result.best_recommendation.company }} {{ result.best_recommendation.model }})</div>
          </div>
          <div class="table-scroll">
            <table class="clean-table">
              <thead>
                <tr>
                  <th>Tenor</th>
                  <th>Bunga / Thn</th>
                  <th>Cicilan / Bulan</th>
                  <th>Rasio Gaji (DSR)</th>
                  <th>Keterangan</th>
                </tr>
              </thead>
              <tbody>
                <tr
                  v-for="sim in result.tenor_simulations"
                  :key="sim.tenor_months"
                  :class="{ 'active-row': sim.tenor_months === result.price_detection.tenor_months }"
                >
                  <td class="mono">{{ sim.tenor_months }} Bulan</td>
                  <td class="mono">{{ sim.interest_rate_pa }}%</td>
                  <td class="mono">{{ formatIDR(sim.monthly_installment_idr) }}</td>
                  <td class="mono">{{ sim.dsr_percentage }}%</td>
                  <td>{{ sim.status }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <div class="surface-card">
          <div class="surface-header">
            <div class="surface-title">Faktor Penentu Rekomendasi</div>
          </div>
          <div class="table-scroll">
            <table class="clean-table">
              <thead>
                <tr>
                  <th>Faktor Pertimbangan</th>
                  <th>Kondisi Anda</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="df in result.decision_factors" :key="df.feature">
                  <td>
                    <div class="display-font" style="font-weight: 700;">{{ df.feature }}</div>
                    <div style="font-size: 0.75rem; color: var(--text-500);">{{ df.explanation }}</div>
                  </td>
                  <td class="mono">{{ df.value }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </main>

    <!-- =================================================================== -->
    <!-- PAGE 3: VEHICLE CATALOG (ALL MODELS WITH REAL PHOTOS)               -->
    <!-- =================================================================== -->
    <main v-if="currentPage === 'catalog'" class="results-shell">
      <div class="surface-card">
        <div class="surface-header">
          <div>
            <div class="surface-title">Showroom Katalog {{ catalog.length || 56 }} Model Mobil Resmi di Indonesia</div>
            <div style="font-size: 0.8rem; color: var(--text-500);">Visualisasi unit &amp; harga OTR/MSRP resmi lintas 8 pabrikan otomotif (Rp 170 Juta – Rp 970 Juta)</div>
          </div>
          <div style="display: flex; gap: 0.6rem; flex-wrap: wrap;">
            <input
              v-model="catalogSearch"
              type="text"
              class="input-control"
              placeholder="Cari nama mobil atau merek..."
              style="width: 210px; padding: 0.48rem 0.8rem; font-size: 0.84rem;"
            />
            <select
              v-model="catalogFilterBody"
              class="select-control"
              style="width: 170px; padding: 0.48rem 0.8rem; font-size: 0.84rem;"
            >
              <option value="All">Semua Jenis Bodi</option>
              <option value="SUV">SUV</option>
              <option value="MPV">MPV</option>
              <option value="Hatchback">Hatchback / City</option>
              <option value="Sedan">Sedan</option>
              <option value="Pickup">Pickup / Niaga</option>
            </select>
            <select
              v-model="catalogFilterTier"
              class="select-control"
              style="width: 175px; padding: 0.48rem 0.8rem; font-size: 0.84rem;"
            >
              <option value="All">Semua Segmen Harga</option>
              <option value="Premium">Segmen Premium</option>
              <option value="Mid-Market">Segmen Mid-Market</option>
              <option value="Entry-Level">Segmen Entry-Level</option>
            </select>
          </div>
        </div>
        <div class="surface-body">
          <div class="cars-grid-3">
            <div v-for="c in filteredCatalog" :key="c.id" class="car-item-card">
              <div class="car-card-media">
                <img :src="getCarImageUrl(c.model)" :alt="c.company + ' ' + c.model" />
                <div class="car-card-overlay-top">
                  <span class="rank-glass-pill">{{ c.company.toUpperCase() }}</span>
                  <span class="status-pill ideal">{{ c.brand_tier }}</span>
                </div>
              </div>
              <div class="car-card-content">
                <div>
                  <h3 class="car-card-name">{{ c.company }} {{ c.model }}</h3>
                  <div class="car-card-price">{{ formatIDR(c.price_idr) }}</div>
                  <div class="car-card-specs">
                    {{ c.body_style }} • {{ c.transmission }} • {{ c.engine }} ({{ c.powertrain_type }})
                  </div>
                </div>
                <div class="car-card-footer">
                  <span>Terjual: <strong class="mono">{{ c.total_sales.toLocaleString('id-ID') }} Unit</strong></span>
                  <span>Rating: <strong class="mono" style="color: #D97706;">★ {{ c.avg_satisfaction.toFixed(2) }}</strong></span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>

    <!-- =================================================================== -->
    <!-- PAGE 4: 38-PROVINCE REGIONAL MARKET INSIGHTS                        -->
    <!-- =================================================================== -->
    <main v-if="currentPage === 'market' && analyticsData" class="results-shell">
      <div class="surface-card">
        <div class="surface-header">
          <div>
            <div class="surface-title">Peta Pasar Otomotif Seluruh Daerah Indonesia (38 Provinsi &amp; 144 Kota/Kabupaten)</div>
            <div style="font-size: 0.79rem; color: var(--text-500);">Rata-rata harga kendaraan, pendapatan daerah, dan model terpopuler di setiap kota</div>
          </div>
          <input
            v-model="regionSearch"
            type="text"
            class="input-control"
            placeholder="Cari provinsi atau kota..."
            style="width: 240px; padding: 0.45rem 0.75rem; font-size: 0.83rem;"
          />
        </div>
        <div class="table-scroll" style="max-height: 520px; overflow-y: auto;">
          <table class="clean-table">
            <thead>
              <tr>
                <th>Provinsi</th>
                <th>Kota / Kabupaten</th>
                <th>Dealer Resmi</th>
                <th>Median Pendapatan / Thn</th>
                <th>Rata-rata Harga Mobil</th>
                <th>Mobil Terlaris Daerah</th>
                <th>Porsi Kredit</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="reg in filteredRegions" :key="reg.id">
                <td class="display-font" style="font-weight: 700;">{{ reg.province }}</td>
                <td>{{ reg.city }}</td>
                <td>{{ reg.primary_dealer }}</td>
                <td class="mono">{{ formatIDR(reg.median_income_idr) }}</td>
                <td class="mono">{{ formatIDR(reg.avg_vehicle_price_idr) }}</td>
                <td>{{ reg.top_brand }} {{ reg.top_model }} ({{ reg.top_body_style }})</td>
                <td class="mono">{{ (reg.credit_share * 100).toFixed(1) }}%</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </main>

    <!-- =================================================================== -->
    <!-- FLOATING AI AUTOMOTIVE CONSULTANT CHATBOT                           -->
    <!-- =================================================================== -->
    <button class="chat-fab" @click="isChatOpen = !isChatOpen">
      <span>💬 Konsultan AI Otomotif</span>
    </button>

    <div v-if="isChatOpen" class="chat-drawer">
      <div class="chat-header">
        <div>
          <div class="display-font" style="font-weight: 800; font-size: 0.96rem;">Konsultan AI OtoNusantara</div>
          <div style="font-size: 0.73rem; color: #BAE6FD;">Tanya rekomendasi mobil, DP, &amp; simulasi kredit</div>
        </div>
        <button
          style="background: transparent; border: none; color: #FFFFFF; font-size: 1.15rem; cursor: pointer;"
          @click="isChatOpen = false"
        >
          ✕
        </button>
      </div>

      <div ref="chatScrollBox" class="chat-messages">
        <div
          v-for="(msg, i) in chatMessages"
          :key="i"
          class="chat-bubble"
          :class="msg.role"
        >
          <div v-if="msg.role === 'ai'" class="chat-markdown" v-html="formatChatMarkdown(msg.text)"></div>
          <span v-else>{{ msg.text }}</span>
        </div>
        <div v-if="isChatLoading" class="chat-bubble ai" style="color: var(--text-500);">
          Sedang menghitung simulasi &amp; rekomendasi...
        </div>
      </div>

      <div class="chat-prompts">
        <button class="chat-prompt-chip" @click="sendQuickPrompt('Berapa harga mobil yang cocok kalau gaji saya 4 juta sebulan?')">
          Gaji 4 Jt/bln cocok mobil apa?
        </button>
        <button class="chat-prompt-chip" @click="sendQuickPrompt('Mobil SUV terbaik untuk gaji 15 juta/bulan?')">
          SUV gaji 15 Jt/bln?
        </button>
        <button class="chat-prompt-chip" @click="sendQuickPrompt('Bandingkan BYD Atto 3 vs Hyundai Creta')">
          BYD Atto 3 vs Creta
        </button>
      </div>

      <form class="chat-input-bar" @submit.prevent="sendChatMessage">
        <input
          v-model="chatInput"
          type="text"
          class="input-control"
          placeholder="Tulis pertanyaan Anda..."
          style="padding: 0.55rem 0.75rem; font-size: 0.84rem;"
        />
        <button
          type="submit"
          class="btn-gradient-lg"
          style="padding: 0.55rem 1.05rem; font-size: 0.84rem;"
          :disabled="isChatLoading"
        >
          Kirim
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, nextTick } from 'vue'

const FALLBACK_38_PROVINCES = {
  'Aceh': ['Banda Aceh', 'Lhokseumawe', 'Langsa', 'Meulaboh'],
  'Sumatera Utara': ['Medan', 'Binjai', 'Pematangsiantar', 'Deli Serdang', 'Tebing Tinggi'],
  'Sumatera Barat': ['Padang', 'Bukittinggi', 'Payakumbuh', 'Solok'],
  'Riau': ['Pekanbaru', 'Dumai', 'Bengkalis', 'Kampar'],
  'Kepulauan Riau': ['Batam', 'Tanjungpinang', 'Bintan', 'Karimun'],
  'Jambi': ['Jambi', 'Sungai Penuh', 'Muaro Jambi', 'Bungo'],
  'Sumatera Selatan': ['Palembang', 'Prabumulih', 'Lubuklinggau', 'Muara Enim'],
  'Kepulauan Bangka Belitung': ['Pangkalpinang', 'Tanjung Pandan', 'Sungailiat'],
  'Bengkulu': ['Bengkulu', 'Curup', 'Mukomuko'],
  'Lampung': ['Bandar Lampung', 'Metro', 'Lampung Selatan', 'Pringsewu'],
  'DKI Jakarta': ['Jakarta Selatan', 'Jakarta Pusat', 'Jakarta Barat', 'Jakarta Utara', 'Jakarta Timur'],
  'Banten': ['Tangerang', 'Tangerang Selatan', 'Serang', 'Cilegon'],
  'Jawa Barat': ['Bandung', 'Bekasi', 'Depok', 'Bogor', 'Cirebon', 'Karawang', 'Sukabumi'],
  'Jawa Tengah': ['Semarang', 'Solo (Surakarta)', 'Magelang', 'Pekalongan', 'Tegal', 'Purwokerto'],
  'DI Yogyakarta': ['Yogyakarta', 'Sleman', 'Bantul'],
  'Jawa Timur': ['Surabaya', 'Malang', 'Sidoarjo', 'Gresik', 'Kediri', 'Jember', 'Banyuwangi'],
  'Bali': ['Denpasar', 'Badung', 'Gianyar', 'Singaraja'],
  'Nusa Tenggara Barat': ['Mataram', 'Bima', 'Sumbawa Besar', 'Lombok Tengah'],
  'Nusa Tenggara Timur': ['Kupang', 'Labuan Bajo', 'Maumere', 'Ende'],
  'Kalimantan Barat': ['Pontianak', 'Singkawang', 'Kubu Raya', 'Ketapang'],
  'Kalimantan Tengah': ['Palangka Raya', 'Sampit', 'Pangkalan Bun'],
  'Kalimantan Selatan': ['Banjarmasin', 'Banjarbaru', 'Martapura', 'Tabalong'],
  'Kalimantan Timur': ['Balikpapan', 'Samarinda', 'Bontang', 'Kutai Kartanegara'],
  'Kalimantan Utara': ['Tarakan', 'Tanjung Selor', 'Nunukan'],
  'Sulawesi Utara': ['Manado', 'Bitung', 'Tomohon', 'Kotamobagu'],
  'Gorontalo': ['Gorontalo', 'Limboto', 'Marisa'],
  'Sulawesi Tengah': ['Palu', 'Luwuk', 'Poso', 'Morowali'],
  'Sulawesi Barat': ['Mamuju', 'Majene', 'Polewali Mandar'],
  'Sulawesi Selatan': ['Makassar', 'Parepare', 'Palopo', 'Maros', 'Gowa'],
  'Sulawesi Tenggara': ['Kendari', 'Baubau', 'Kolaka'],
  'Maluku': ['Ambon', 'Tual', 'Masohi'],
  'Maluku Utara': ['Ternate', 'Tidore Kepulauan', 'Sofifi', 'Tobelo'],
  'Papua': ['Jayapura', 'Sentani', 'Biak'],
  'Papua Barat': ['Manokwari', 'Fakfak', 'Kaimana'],
  'Papua Barat Daya': ['Sorong', 'Raja Ampat', 'Teminabuan'],
  'Papua Tengah': ['Nabire', 'Timika (Mimika)'],
  'Papua Pegunungan': ['Wamena (Jayawijaya)'],
  'Papua Selatan': ['Merauke', 'Tanah Merah']
}

const currentPage = ref('intake')
const wizardStep = ref(1)
const nameError = ref('')
const isLoading = ref(false)

function goToStep(step) {
  if (step > 1 && !String(form.customer_name || '').trim()) {
    nameError.value = 'Nama lengkap wajib diisi sebelum melanjutkan.'
    wizardStep.value = 1
    return
  }
  nameError.value = ''
  wizardStep.value = step
}

const provincesMap = ref({ ...FALLBACK_38_PROVINCES })
const catalog = ref([])
const catalogSearch = ref('')
const catalogFilterBody = ref('All')
const catalogFilterTier = ref('All')
const regionSearch = ref('')
const analyticsData = ref(null)
const result = ref(null)

const monthlyIncomeInput = ref(20000000)

const form = reactive({
  customer_name: '',
  customer_age: 32,
  gender: 'Male',
  marital_status: 'Married',
  education_level: 'Bachelor',
  occupation: 'Engineer',
  annual_income_idr: 240000000,
  province: 'DKI Jakarta',
  city: 'Jakarta Selatan',
  preferred_body_style: 'SUV',
  preferred_transmission: 'Automatic',
  preferred_powertrain: 'All',
  preferred_brand: 'All',
  purchase_type: 'Family',
  insurance_type: 'All Risk',
  trade_in: 'No',
  dp_percent: 30,
  tenor_months: 36
})

const occupationOptions = [
  { value: 'Engineer', label: 'Engineer / Insinyur Teknik' },
  { value: 'Programmer', label: 'Programmer / Software Engineer (IT)' },
  { value: 'Manager', label: 'Manager / Manajer Korporat' },
  { value: 'Business Owner', label: 'Business Owner / Pengusaha & Wirausaha' },
  { value: 'Accountant', label: 'Accountant / Akuntan & Keuangan' },
  { value: 'Doctor', label: 'Doctor / Dokter & Tenaga Medis' },
  { value: 'Civil Servant', label: 'Civil Servant / ASN & PNS' },
  { value: 'Architect', label: 'Architect / Arsitek & Desainer' },
  { value: 'Lecturer', label: 'Lecturer / Dosen Perguruan Tinggi' },
  { value: 'Teacher', label: 'Teacher / Guru Pendidik' },
  { value: 'Sales', label: 'Sales & Marketing Executive' },
  { value: 'Police Officer', label: 'Police Officer / Anggota Polri' },
  { value: 'Military Officer', label: 'Military Officer / Perwira TNI' },
  { value: 'Driver', label: 'Driver / Transportasi Profesional' },
  { value: 'Farmer', label: 'Farmer / Agribisnis & Perkebunan' }
]

const bodyStyleChoices = [
  { value: 'SUV', title: 'SUV', desc: 'Ground clearance tinggi & tangguh' },
  { value: 'MPV', title: 'MPV 7-Seater', desc: 'Kabin luas untuk keluarga' },
  { value: 'Hatchback', title: 'Hatchback / City', desc: 'Lincah & irit di perkotaan' },
  { value: 'Sedan', title: 'Sedan Eksekutif', desc: 'Kenyamanan & aerodinamika premium' },
  { value: 'Pickup', title: 'Pickup Double Cab', desc: 'Niaga & medan berat' },
  { value: 'All', title: 'Semua Tipe Bodi', desc: 'Cari otomatis dari seluruh tipe' }
]

const provinceList = computed(() => Object.keys(provincesMap.value).sort())

const availableCities = computed(() => {
  const list = provincesMap.value[form.province]
  if (!list || list.length === 0) return [form.city]
  return list.map(item => (typeof item === 'string' ? item : item.city))
})

const filteredCatalog = computed(() => {
  return catalog.value.filter(item => {
    const matchBody = catalogFilterBody.value === 'All' || item.body_style === catalogFilterBody.value
    const matchTier = catalogFilterTier.value === 'All' || item.brand_tier === catalogFilterTier.value
    const q = catalogSearch.value.trim().toLowerCase()
    const matchQ = !q || item.model.toLowerCase().includes(q) || item.company.toLowerCase().includes(q) || item.body_style.toLowerCase().includes(q)
    return matchBody && matchTier && matchQ
  })
})

const cashVsCredit = computed(() => {
  if (!result.value || !result.value.best_recommendation) return null
  const best = result.value.best_recommendation
  const pd = result.value.price_detection
  const cs = result.value.customer_summary

  const cashTotal = Number(best.price_idr)
  const creditTotal = Number(best.dp_idr) + Number(best.monthly_installment_idr) * Number(pd.tenor_months)
  const totalInterest = Math.max(0, creditTotal - cashTotal)
  const dsr = Number(best.dsr_percentage)
  const pir = Number(best.price_to_income_ratio)

  const preferCash = (pir < 0.80 && cs.annual_income_idr >= 450000000) || dsr > 48.0

  let winnerLabel = preferCash ? 'Tunai (Cash)' : `Kredit ${pd.tenor_months} Bln`
  let verdictTitle = ''
  let verdictReason = ''

  if (pir < 0.80 && cs.annual_income_idr >= 450000000) {
    verdictTitle = `Lebih Baik Beli Tunai (Cash) — Hemat ${formatIDR(totalInterest)}`
    verdictReason = `Harga mobil hanya ${pir}x pendapatan tahunan Anda. Membayar tunai menghemat biaya bunga sebesar ${formatIDR(totalInterest)} tanpa membebani arus kas bulanan.`
  } else if (dsr <= 35.0) {
    verdictTitle = `Lebih Baik Kredit (${pd.tenor_months} Bulan) — Arus Kas & Tabungan Aman`
    verdictReason = `Cicilan ${formatIDR(best.monthly_installment_idr)}/bln hanya memakan ${dsr}% gaji bulanan (di bawah batas aman 35%). Dana tunai Anda tetap likuid untuk kebutuhan darurat atau investasi.`
  } else if (dsr <= 48.0) {
    verdictTitle = `Kredit Masih Layak, atau Pertimbangkan Tenor Lebih Panjang`
    verdictReason = `Beban cicilan saat ini ${dsr}% dari gaji (zona moderat). Jika ingin lebih hemat bunga ${formatIDR(totalInterest)}, pilih Tunai; jika ingin cicilan lebih ringan, perpanjang tenor ke 48–60 bulan.`
  } else {
    verdictTitle = `Disarankan Tunai atau Perbesar DP / Perpanjang Tenor`
    verdictReason = `Cicilan pada tenor ${pd.tenor_months} bulan mencapai ${dsr}% dari gaji (melebihi batas ideal 35%). Untuk keamanan finansial, disarankan membeli secara Tunai atau menaikkan DP / memilih tenor 48–60 bulan.`
  }

  return {
    cashTotal,
    creditTotal,
    totalInterest,
    preferCash,
    winnerLabel,
    verdictTitle,
    verdictReason
  }
})

const filteredRegions = computed(() => {
  if (!analyticsData.value || !analyticsData.value.regional_stats) return []
  const q = regionSearch.value.trim().toLowerCase()
  if (!q) return analyticsData.value.regional_stats
  return analyticsData.value.regional_stats.filter(
    r => r.province.toLowerCase().includes(q) || r.city.toLowerCase().includes(q) || r.top_model.toLowerCase().includes(q)
  )
})

function getCarImageUrl(modelName) {
  if (!modelName) return '/cars/raize.jpg'
  const slug = String(modelName).toLowerCase().replace(/\s+/g, '-').replace(/\//g, '-')
  return `/cars/${slug}.jpg`
}

function syncAnnualIncome() {
  form.annual_income_idr = Math.round(Number(monthlyIncomeInput.value || 0) * 12)
}

function onProvinceChange() {
  const cities = availableCities.value
  if (cities.length > 0) {
    form.city = cities[0]
  }
}

function resetToInputWizard() {
  currentPage.value = 'intake'
  wizardStep.value = 1
}

function formatIDR(val) {
  if (val === null || val === undefined) return 'Rp 0'
  return 'Rp ' + Math.round(Number(val)).toLocaleString('id-ID')
}

function formatCompactIDR(val) {
  const n = Number(val || 0)
  if (n >= 1_000_000_000) {
    return 'Rp ' + (n / 1_000_000_000).toFixed(2) + ' M'
  }
  return 'Rp ' + (n / 1_000_000).toFixed(1) + ' Jt'
}

const API_BASE = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/+$/, '')
const apiUrl = (path) => `${API_BASE}${path}`

async function loadInitialCatalogAndMetadata() {
  try {
    const [metaRes, catRes] = await Promise.all([
      fetch(apiUrl('/api/metadata')),
      fetch(apiUrl('/api/catalog'))
    ])
    if (metaRes.ok) {
      const mData = await metaRes.json()
      if (mData.provinces_map && Object.keys(mData.provinces_map).length > 0) {
        provincesMap.value = mData.provinces_map
      }
    }
    if (catRes.ok) {
      const cData = await catRes.json()
      catalog.value = cData.catalog || []
    }
  } catch (e) {
    console.warn('Using built-in 38-province fallback map:', e)
  }
}

async function submitDetection() {
  syncAnnualIncome()
  isLoading.value = true
  try {
    const res = await fetch(apiUrl('/api/detect-and-recommend'), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(form)
    })
    if (res.ok) {
      result.value = await res.json()
      currentPage.value = 'result'
      window.scrollTo({ top: 0, behavior: 'smooth' })
    }
  } catch (e) {
    console.error('Detection error:', e)
  } finally {
    isLoading.value = false
  }
}

async function openMarketInsights() {
  currentPage.value = 'market'
  try {
    const res = await fetch(apiUrl('/api/analytics'))
    if (res.ok) {
      analyticsData.value = await res.json()
    }
  } catch (e) {
    console.error('Market analytics error:', e)
  }
}

function fillSample(type) {
  if (type === 'young') {
    monthlyIncomeInput.value = 16000000
    Object.assign(form, {
      customer_name: 'Kevin Wijaya',
      customer_age: 28,
      gender: 'Male',
      marital_status: 'Single',
      education_level: 'Bachelor',
      occupation: 'Programmer',
      annual_income_idr: 192000000,
      province: 'DKI Jakarta',
      city: 'Jakarta Selatan',
      preferred_body_style: 'Hatchback',
      preferred_transmission: 'Automatic',
      preferred_powertrain: 'All',
      trade_in: 'No',
      dp_percent: 25,
      tenor_months: 48
    })
  } else if (type === 'family') {
    monthlyIncomeInput.value = 28000000
    Object.assign(form, {
      customer_name: 'Budi Santoso',
      customer_age: 44,
      gender: 'Male',
      marital_status: 'Married',
      education_level: 'Bachelor',
      occupation: 'Manager',
      annual_income_idr: 336000000,
      province: 'Jawa Barat',
      city: 'Bandung',
      preferred_body_style: 'MPV',
      preferred_transmission: 'Automatic',
      preferred_powertrain: 'All',
      trade_in: 'Yes',
      dp_percent: 30,
      tenor_months: 36
    })
  } else if (type === 'executive') {
    monthlyIncomeInput.value = 75000000
    Object.assign(form, {
      customer_name: 'Dr. Siti Rahmawati',
      customer_age: 48,
      gender: 'Female',
      marital_status: 'Married',
      education_level: 'Doctorate',
      occupation: 'Doctor',
      annual_income_idr: 900000000,
      province: 'Jawa Timur',
      city: 'Surabaya',
      preferred_body_style: 'SUV',
      preferred_transmission: 'Automatic',
      preferred_powertrain: 'All',
      trade_in: 'Yes',
      dp_percent: 35,
      tenor_months: 24
    })
  }
}

const isChatOpen = ref(false)
const isChatLoading = ref(false)
const chatInput = ref('')
const chatScrollBox = ref(null)
const chatMessages = ref([
  {
    role: 'ai',
    text: 'Halo! Saya Konsultan AI OtoNusantara. Anda bisa bertanya tentang rekomendasi mobil sesuai gaji & daerah Anda, perbandingan model (ICE vs EV), atau simulasi kredit yang aman.'
  }
])

function formatChatMarkdown(rawText) {
  if (!rawText) return ''
  let safe = String(rawText)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
  // Headings ### or ##
  safe = safe.replace(/^###\s+(.+)$/gm, '<strong style="display:block;margin-top:0.55rem;color:#0F172A;">$1</strong>')
  safe = safe.replace(/^##\s+(.+)$/gm, '<strong style="display:block;margin-top:0.6rem;color:#0F172A;">$1</strong>')
  // Bold **text**
  safe = safe.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
  // Bullet lines starting with * or -
  safe = safe.replace(/^\s*[\*\-]\s+(.+)$/gm, '• $1')
  // Horizontal rule ---
  safe = safe.replace(/^---+$/gm, '<hr style="border:none;border-top:1px solid #E2E8F0;margin:0.5rem 0;" />')
  // Line breaks
  safe = safe.replace(/\n/g, '<br/>')
  return safe
}

async function scrollToChatBottom() {
  await nextTick()
  if (chatScrollBox.value) {
    chatScrollBox.value.scrollTop = chatScrollBox.value.scrollHeight
  }
}

async function sendChatMessage() {
  const text = chatInput.value.trim()
  if (!text || isChatLoading.value) return

  chatMessages.value.push({ role: 'user', text })
  chatInput.value = ''
  isChatLoading.value = true
  await scrollToChatBottom()

  const ctxPayload = {
    customer_name: form.customer_name,
    customer_age: form.customer_age,
    occupation: form.occupation,
    province: form.province,
    city: form.city,
    annual_income_idr: form.annual_income_idr,
    optimal_price_idr: result.value?.price_detection?.detected_optimal_price_idr || null,
    best_car: result.value ? `${result.value.best_recommendation.company} ${result.value.best_recommendation.model}` : null
  }

  try {
    const res = await fetch(apiUrl('/api/chat'), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: text, context: ctxPayload })
    })
    const data = await res.json()
    chatMessages.value.push({
      role: 'ai',
      text: data.reply || 'Maaf, terjadi kendala saat menghubungi konsultan AI.'
    })
  } catch (e) {
    chatMessages.value.push({
      role: 'ai',
      text: 'Pastikan server backend aktif untuk berkonsultasi dengan AI.'
    })
  } finally {
    isChatLoading.value = false
    await scrollToChatBottom()
  }
}

function sendQuickPrompt(promptText) {
  chatInput.value = promptText
  sendChatMessage()
}

function askAiAboutResult() {
  isChatOpen.value = true
  if (result.value) {
    const b = result.value.best_recommendation
    chatInput.value = `Jelaskan mengapa ${b.company} ${b.model} (Rp ${(b.price_idr / 1e6).toFixed(0)} Juta) cocok untuk profil saya di ${form.city} dengan gaji Rp ${(monthlyIncomeInput.value / 1e6).toFixed(1)} Juta/bulan?`
    sendChatMessage()
  }
}

onMounted(() => {
  loadInitialCatalogAndMetadata()
})
</script>
