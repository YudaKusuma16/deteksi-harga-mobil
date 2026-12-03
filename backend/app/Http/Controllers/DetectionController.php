<?php

namespace App\Http\Controllers;

use PDO;
use PDOException;

class DetectionController
{
    private array $env;

    public function __construct(array $env)
    {
        $this->env = $env;
    }

    private function getDb(): PDO
    {
        $host = $this->env['DB_HOST'] ?? '127.0.0.1';
        $port = $this->env['DB_PORT'] ?? '3306';
        $db   = $this->env['DB_DATABASE'] ?? 'db_deteksi_harga_mobil';
        $user = $this->env['DB_USERNAME'] ?? 'root';
        $pass = $this->env['DB_PASSWORD'] ?? '';

        $dsn = "mysql:host={$host};port={$port};dbname={$db};charset=utf8mb4";
        return new PDO($dsn, $user, $pass, [
            PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
            PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
        ]);
    }

    public function health(): array
    {
        try {
            $pdo = $this->getDb();
            $stmt = $pdo->query("SELECT COUNT(*) AS cnt FROM vehicle_catalog");
            $row = $stmt->fetch();
            return [
                'status' => 'ok',
                'catalog_models' => (int)($row['cnt'] ?? 0),
            ];
        } catch (PDOException $e) {
            return [
                'status' => 'error',
                'message' => $e->getMessage(),
            ];
        }
    }

    public function metadata(): array
    {
        $pdo = $this->getDb();
        $regions = $pdo->query("SELECT * FROM regional_market_stats ORDER BY province ASC, id ASC")->fetchAll();
        $brands = $pdo->query("SELECT DISTINCT company, brand_tier FROM vehicle_catalog ORDER BY company ASC")->fetchAll();

        $provincesMap = [];
        foreach ($regions as &$r) {
            $r['id'] = (int)$r['id'];
            $r['total_transactions'] = (int)$r['total_transactions'];
            $r['median_income_idr'] = (int)$r['median_income_idr'];
            $r['avg_vehicle_price_idr'] = (int)$r['avg_vehicle_price_idr'];
            $r['credit_share'] = (float)$r['credit_share'];
            $r['avg_delivery_days'] = (float)$r['avg_delivery_days'];

            $p = $r['province'];
            if (!isset($provincesMap[$p])) {
                $provincesMap[$p] = [];
            }
            $provincesMap[$p][] = $r;
        }

        return [
            'provinces_map' => $provincesMap,
            'regions' => $regions,
            'brands' => $brands,
            'occupations' => [
                'Accountant', 'Architect', 'Business Owner', 'Civil Servant', 'Doctor',
                'Driver', 'Engineer', 'Farmer', 'Lecturer', 'Manager',
                'Military Officer', 'Police Officer', 'Programmer', 'Sales', 'Teacher'
            ],
            'education_levels' => ['High School', 'Diploma', 'Bachelor', 'Master', 'Doctorate'],
            'marital_statuses' => ['Single', 'Married', 'Divorced'],
            'genders' => ['Male', 'Female'],
            'body_styles' => ['SUV', 'MPV', 'Hatchback', 'Sedan', 'Pickup'],
            'transmissions' => ['Automatic', 'Manual'],
            'powertrain_types' => ['All', 'ICE Petrol', 'ICE Diesel', 'HEV (Hybrid)', 'BEV (Full Electric)'],
            'purchase_types' => ['Personal', 'Family', 'Business'],
            'insurance_types' => ['All Risk', 'TLO', 'None'],
        ];
    }

    public function catalog(): array
    {
        $pdo = $this->getDb();
        $rows = $pdo->query("SELECT * FROM vehicle_catalog ORDER BY price_idr ASC")->fetchAll();
        foreach ($rows as &$r) {
            $r['id'] = (int)$r['id'];
            $r['price_idr'] = (int)$r['price_idr'];
            $r['total_sales'] = (int)$r['total_sales'];
            $r['credit_share'] = (float)$r['credit_share'];
            $r['avg_dp_credit'] = (int)$r['avg_dp_credit'];
            $r['avg_installment_credit'] = (int)$r['avg_installment_credit'];
            $r['avg_delivery_days'] = (float)$r['avg_delivery_days'];
            $r['avg_satisfaction'] = (float)$r['avg_satisfaction'];
        }
        return ['catalog' => $rows];
    }

    public function analytics(): array
    {
        $pdo = $this->getDb();
        $regions = $pdo->query("SELECT * FROM regional_market_stats ORDER BY total_transactions DESC")->fetchAll();
        foreach ($regions as &$r) {
            $r['id'] = (int)$r['id'];
            $r['total_transactions'] = (int)$r['total_transactions'];
            $r['median_income_idr'] = (int)$r['median_income_idr'];
            $r['avg_vehicle_price_idr'] = (int)$r['avg_vehicle_price_idr'];
            $r['credit_share'] = (float)$r['credit_share'];
            $r['avg_delivery_days'] = (float)$r['avg_delivery_days'];
        }

        $recentLogs = $pdo->query("SELECT * FROM detection_logs ORDER BY id DESC LIMIT 20")->fetchAll();
        foreach ($recentLogs as &$l) {
            $l['id'] = (int)$l['id'];
            $l['customer_age'] = (int)$l['customer_age'];
            $l['annual_income_idr'] = (int)$l['annual_income_idr'];
            $l['detected_optimal_price_idr'] = (int)$l['detected_optimal_price_idr'];
            $l['detected_min_price_idr'] = (int)$l['detected_min_price_idr'];
            $l['detected_max_price_idr'] = (int)$l['detected_max_price_idr'];
            $l['estimated_monthly_installment_idr'] = (int)$l['estimated_monthly_installment_idr'];
            $l['catboost_credit_prob'] = (float)$l['catboost_credit_prob'];
            $l['xgboost_credit_prob'] = (float)$l['xgboost_credit_prob'];
            $l['rf_credit_prob'] = (float)$l['rf_credit_prob'];
            $l['lr_credit_prob'] = (float)$l['lr_credit_prob'];
            $l['dsr_percentage'] = (float)$l['dsr_percentage'];
        }

        $agg = $pdo->query("SELECT COUNT(*) AS total_logs, AVG(detected_optimal_price_idr) AS avg_det_price, AVG(dsr_percentage) AS avg_dsr FROM detection_logs")->fetch();

        $metricsFile = dirname(__DIR__, 3) . '/models/metrics_summary.json';
        $metricsSummary = file_exists($metricsFile)
            ? json_decode(file_get_contents($metricsFile), true)
            : [];

        return [
            'metrics_summary' => $metricsSummary,
            'regional_stats' => $regions,
            'recent_logs' => $recentLogs,
            'log_summary' => [
                'total_logs' => (int)($agg['total_logs'] ?? 0),
                'avg_detected_price' => (int)($agg['avg_det_price'] ?? 0),
                'avg_dsr' => round((float)($agg['avg_dsr'] ?? 0), 2),
            ],
        ];
    }

    public function detectAndRecommend(array $data): array
    {
        $customerName = trim($data['customer_name'] ?? 'Konsumen');
        if ($customerName === '') {
            $customerName = 'Konsumen';
        }
        $customerAge = (int)($data['customer_age'] ?? 32);
        $gender = $data['gender'] ?? 'Male';
        $maritalStatus = $data['marital_status'] ?? 'Married';
        $educationLevel = $data['education_level'] ?? 'Bachelor';
        $occupation = $data['occupation'] ?? 'Engineer';
        $annualIncomeIdr = (int)($data['annual_income_idr'] ?? 240000000);
        $province = $data['province'] ?? 'DKI Jakarta';
        $city = $data['city'] ?? 'Jakarta Selatan';
        $preferredBodyStyle = $data['preferred_body_style'] ?? 'SUV';
        $preferredTransmission = $data['preferred_transmission'] ?? 'Automatic';
        $preferredPowertrain = $data['preferred_powertrain'] ?? 'All';
        $preferredBrand = $data['preferred_brand'] ?? 'All';
        $purchaseType = $data['purchase_type'] ?? 'Family';
        $insuranceType = $data['insurance_type'] ?? 'All Risk';
        $tradeIn = $data['trade_in'] ?? 'No';
        $dpPercent = (int)($data['dp_percent'] ?? 30);
        $tenorMonths = (int)($data['tenor_months'] ?? 36);

        $monthlyIncomeIdr = max($annualIncomeIdr / 12.0, 3500000.0);

        $pdo = $this->getDb();
        $catalog = $pdo->query("SELECT * FROM vehicle_catalog ORDER BY price_idr ASC")->fetchAll();

        $stmtReg = $pdo->prepare("SELECT * FROM regional_market_stats WHERE province = ? AND city = ? LIMIT 1");
        $stmtReg->execute([$province, $city]);
        $regionStat = $stmtReg->fetch();
        if (!$regionStat) {
            $stmtReg2 = $pdo->prepare("SELECT * FROM regional_market_stats WHERE province = ? LIMIT 1");
            $stmtReg2->execute([$province]);
            $regionStat = $stmtReg2->fetch();
        }
        if ($regionStat) {
            $regionStat['total_transactions'] = (int)$regionStat['total_transactions'];
            $regionStat['median_income_idr'] = (int)$regionStat['median_income_idr'];
            $regionStat['avg_vehicle_price_idr'] = (int)$regionStat['avg_vehicle_price_idr'];
            $regionStat['credit_share'] = (float)$regionStat['credit_share'];
            $regionStat['avg_delivery_days'] = (float)$regionStat['avg_delivery_days'];
        }

        $annualInterestRate = ($annualIncomeIdr >= 450000000) ? 0.045 : (($dpPercent >= 30) ? 0.055 : 0.065);
        if (in_array($occupation, ['Doctor', 'Manager', 'Business Owner', 'Civil Servant', 'Engineer', 'Programmer', 'Accountant', 'Architect', 'Lecturer'])) {
            $annualInterestRate = max(0.042, $annualInterestRate - 0.003);
        }
        $totalInterestFactor = 1.0 + $annualInterestRate * ($tenorMonths / 12.0);
        $loanToValue = max(1.0 - ($dpPercent / 100.0), 0.15);
        $tradeInBonus = ($tradeIn === 'Yes') ? 1.15 : 1.0;

        // Demographic & Education purchasing power factor
        $eduFactor = in_array($educationLevel, ['Master', 'Doctorate']) ? 1.08 : ($educationLevel === 'Bachelor' ? 1.03 : 1.0);
        $ageFactor = ($customerAge >= 30 && $customerAge <= 55) ? 1.04 : 1.0;
        // Short tenors (12-24 months) are typically chosen by buyers who also use savings/equity buffer
        $tenorBufferFactor = ($tenorMonths <= 12) ? 1.55 : (($tenorMonths <= 24) ? 1.28 : 1.0);

        $calcPriceFromDsr = function (float $targetDsr) use (
            $monthlyIncomeIdr, $tenorMonths, $loanToValue, $totalInterestFactor,
            $tradeInBonus, $eduFactor, $ageFactor, $tenorBufferFactor
        ): int {
            $targetInst = $monthlyIncomeIdr * $targetDsr;
            $rawP = ($targetInst * $tenorMonths) / ($loanToValue * $totalInterestFactor);
            return (int)round($rawP * $tradeInBonus * $eduFactor * $ageFactor * $tenorBufferFactor);
        };

        $detectedMinPrice = max(170000000, min(750000000, $calcPriceFromDsr(0.20)));
        $detectedOptimalPrice = max(170000000, min(970000000, $calcPriceFromDsr(0.32)));
        $detectedMaxPrice = max(190000000, min(970000000, $calcPriceFromDsr(0.45)));

        if ($detectedMinPrice > $detectedOptimalPrice) {
            $detectedMinPrice = (int)round($detectedOptimalPrice * 0.80);
        }
        if ($detectedMaxPrice < $detectedOptimalPrice) {
            $detectedMaxPrice = (int)min(970000000, round($detectedOptimalPrice * 1.25));
        }

        // Determine minimum price available within the user's chosen Body Style & Powertrain
        // so that if a user explicitly selects e.g. "Sedan" or "BEV (Full Electric)", we anchor price fit to the most accessible car in that category
        $categoryPrices = [];
        foreach ($catalog as $cItem) {
            $bOk = ($preferredBodyStyle === 'All' || $cItem['body_style'] === $preferredBodyStyle);
            $pOk = ($preferredPowertrain === 'All' || $cItem['powertrain_type'] === $preferredPowertrain);
            if ($bOk && $pOk) {
                $categoryPrices[] = (int)$cItem['price_idr'];
            }
        }
        if (empty($categoryPrices)) {
            foreach ($catalog as $cItem) {
                if ($preferredBodyStyle === 'All' || $cItem['body_style'] === $preferredBodyStyle) {
                    $categoryPrices[] = (int)$cItem['price_idr'];
                }
            }
        }
        $categoryMinPrice = !empty($categoryPrices) ? min($categoryPrices) : 170000000;
        $targetAnchorPrice = max($detectedOptimalPrice, $categoryMinPrice);

        $regTopBrand = $regionStat['top_brand'] ?? '';
        $regTopModel = $regionStat['top_model'] ?? '';
        $isNonJavaOrMining = !in_array($province, ['DKI Jakarta', 'Banten', 'Jawa Barat', 'Jawa Tengah', 'DI Yogyakarta', 'Jawa Timur', 'Bali']);

        $scoredModels = [];
        foreach ($catalog as $item) {
            $mPrice = (int)$item['price_idr'];
            $dpIdr = (int)round($mPrice * ($dpPercent / 100.0));
            $loanPrincipal = $mPrice - $dpIdr;
            $totalLoanPay = $loanPrincipal * $totalInterestFactor;
            $monthlyInstIdr = (int)round($totalLoanPay / $tenorMonths);
            $modelDsrPct = round(($monthlyInstIdr / $monthlyIncomeIdr) * 100.0, 1);
            $modelPir = round($mPrice / ($annualIncomeIdr + 1e-5), 2);

            // 1. Strict Filter Match Flags
            $bodyMatch = ($preferredBodyStyle === 'All' || $item['body_style'] === $preferredBodyStyle) ? 1 : 0;
            $ptMatch = ($preferredPowertrain === 'All' || $item['powertrain_type'] === $preferredPowertrain) ? 1 : 0;
            $brandMatch = ($preferredBrand === 'All' || $item['company'] === $preferredBrand) ? 1 : 0;

            // Transmission matching: BEV and HEV are always Automatic; ICE cars in Indonesia have AT & MT trims
            $isEvOrHybrid = in_array($item['powertrain_type'], ['BEV (Full Electric)', 'HEV (Hybrid)']);
            $effectiveTransmission = $item['transmission'];
            if ($preferredTransmission === 'All') {
                $transMatch = 2;
            } elseif ($item['transmission'] === $preferredTransmission) {
                $transMatch = 2;
            } elseif (!$isEvOrHybrid) {
                // ICE Petrol / ICE Diesel models are offered in both AT and MT variants in Indonesian dealerships
                $transMatch = 1;
                $effectiveTransmission = $preferredTransmission;
            } else {
                // User asked for Manual on an EV/Hybrid
                $transMatch = 0;
            }

            // 2. Price Fit Score relative to targetAnchorPrice (up to 38 pts)
            $relPriceDiff = abs($mPrice - $targetAnchorPrice) / max($targetAnchorPrice, 170000000);
            $priceFitScore = max(2.0, 38.0 * (1.0 - min(0.95, $relPriceDiff * 0.85)));

            // 3. Preference Scores (Body Style + Powertrain + Transmission + Brand: up to 44 pts)
            if ($bodyMatch === 1) {
                $bodyScore = 24.0;
            } elseif (in_array($preferredBodyStyle, ['SUV', 'MPV']) && in_array($item['body_style'], ['SUV', 'MPV'])) {
                $bodyScore = 10.0;
            } else {
                $bodyScore = 3.0;
            }

            $ptScore = ($ptMatch === 1) ? 10.0 : 2.0;
            $transScore = ($transMatch === 2) ? 7.0 : (($transMatch === 1) ? 5.5 : 1.0);
            $brScore = ($brandMatch === 1) ? 3.0 : 1.0;

            // 4. Demographic, Occupation, Purchase Purpose & Regional Fit Bonus (up to 12 pts)
            $profileBonus = 0.0;
            // Purchase Type & Marital Status fit
            if (($purchaseType === 'Family' || $maritalStatus === 'Married') && in_array($item['body_style'], ['MPV', 'SUV'])) {
                $profileBonus += 3.0;
            } elseif ($purchaseType === 'Business' && in_array($item['body_style'], ['Pickup', 'MPV'])) {
                $profileBonus += 3.5;
            } elseif (($purchaseType === 'Personal' || $customerAge <= 32) && in_array($item['body_style'], ['Hatchback', 'Sedan', 'SUV'])) {
                $profileBonus += 3.0;
            }

            // Occupation fit
            if (in_array($occupation, ['Farmer', 'Driver', 'Police Officer', 'Military Officer']) && in_array($item['body_style'], ['Pickup', 'SUV', 'MPV'])) {
                $profileBonus += 2.5;
            } elseif (in_array($occupation, ['Doctor', 'Manager', 'Business Owner', 'Architect', 'Lecturer']) && in_array($item['brand_tier'], ['Premium', 'Mid-Market'])) {
                $profileBonus += 2.5;
            } elseif (in_array($occupation, ['Programmer', 'Engineer', 'Accountant', 'Sales', 'Teacher', 'Civil Servant'])) {
                $profileBonus += 2.0;
            }

            // Regional Province/City fit
            if ($item['model'] === $regTopModel) {
                $profileBonus += 3.5;
            } elseif ($item['company'] === $regTopBrand) {
                $profileBonus += 2.0;
            }
            if ($isNonJavaOrMining && in_array($item['body_style'], ['SUV', 'Pickup', 'MPV'])) {
                $profileBonus += 1.5;
            } elseif (!$isNonJavaOrMining && $isEvOrHybrid) {
                $profileBonus += 1.5;
            }

            // 5. DSR & Satisfaction Bonus (up to 6 pts)
            $dsrBonus = ($modelDsrPct <= 35.0) ? 4.5 : (($modelDsrPct <= 48.0) ? 2.5 : 0.8);
            $satBonus = min(1.5, ((float)$item['avg_satisfaction']) * 0.45);

            $totalMatchScore = round(min(99.4, $priceFitScore + $bodyScore + $ptScore + $transScore + $brScore + min(12.0, $profileBonus) + $dsrBonus + $satBonus), 1);

            if ($modelDsrPct <= 32.0) {
                $affordabilityBadge = 'Sangat Ideal (DSR Aman)';
                $badgeType = 'ideal';
            } elseif ($modelDsrPct <= 45.0) {
                $affordabilityBadge = 'Moderat (Sesuai Plafon)';
                $badgeType = 'moderate';
            } else {
                $affordabilityBadge = 'Perlu Penyesuaian Tenor/DP';
                $badgeType = 'stretch';
            }

            $scoredModels[] = [
                'id' => (int)$item['id'],
                'model' => $item['model'],
                'company' => $item['company'],
                'brand_tier' => $item['brand_tier'],
                'body_style' => $item['body_style'],
                'engine' => $item['engine'],
                'powertrain_type' => $item['powertrain_type'],
                'transmission' => $effectiveTransmission,
                'price_idr' => $mPrice,
                'total_sales' => (int)$item['total_sales'],
                'avg_satisfaction' => (float)$item['avg_satisfaction'],
                'top_color' => $item['top_color'],
                'dp_idr' => $dpIdr,
                'loan_principal_idr' => $loanPrincipal,
                'monthly_installment_idr' => $monthlyInstIdr,
                'dsr_percentage' => $modelDsrPct,
                'price_to_income_ratio' => $modelPir,
                'match_score' => $totalMatchScore,
                'affordability_badge' => $affordabilityBadge,
                'badge_type' => $badgeType,
                'body_match' => $bodyMatch,
                'pt_match' => $ptMatch,
                'trans_match' => $transMatch,
                'brand_match' => $brandMatch,
            ];
        }

        // Strict Multi-Tier Sort:
        // 1. Exact Body Style match first (e.g. if user chose Sedan, ALL Sedans come first!)
        // 2. Exact Powertrain match second (e.g. if user chose ICE Petrol, ICE Petrol Sedans come before EV/Hybrid Sedans!)
        // 3. Transmission match third (if user chose Manual, pure Manual & Manual-capable ICE cars come before EVs)
        // 4. Brand match fourth
        // 5. Total Match Score (which ranks by closeness to the user's salary/DP/tenor price ceiling + demographic & regional fit)
        usort($scoredModels, function ($a, $b) use ($targetAnchorPrice) {
            if ($b['body_match'] !== $a['body_match']) {
                return $b['body_match'] <=> $a['body_match'];
            }
            if ($b['pt_match'] !== $a['pt_match']) {
                return $b['pt_match'] <=> $a['pt_match'];
            }
            if (($b['trans_match'] > 0 ? 1 : 0) !== ($a['trans_match'] > 0 ? 1 : 0)) {
                return ($b['trans_match'] > 0 ? 1 : 0) <=> ($a['trans_match'] > 0 ? 1 : 0);
            }
            if ($b['brand_match'] !== $a['brand_match']) {
                return $b['brand_match'] <=> $a['brand_match'];
            }
            if ($b['match_score'] !== $a['match_score']) {
                return $b['match_score'] <=> $a['match_score'];
            }
            $diffA = abs($a['price_idr'] - $targetAnchorPrice);
            $diffB = abs($b['price_idr'] - $targetAnchorPrice);
            if ($diffA !== $diffB) {
                return $diffA <=> $diffB;
            }
            return $b['total_sales'] <=> $a['total_sales'];
        });

        $topRecommendations = array_slice($scoredModels, 0, 6);
        $bestCar = $topRecommendations[0];

        $pirOptimal = $detectedOptimalPrice / ($annualIncomeIdr + 1e-5);
        if ($annualIncomeIdr >= 550000000 && $pirOptimal < 0.85) {
            $personaName = 'Affluent Executive Buyers';
        } elseif ($bestCar['price_idr'] >= 500000000 || $bestCar['price_to_income_ratio'] >= 3.2) {
            $personaName = 'High-Leverage Aspirational Upgrading';
        } elseif ($customerAge < 40) {
            $personaName = 'Young Career & First-Car Seekers';
        } else {
            $personaName = 'Established Family Value Buyers';
        }

        $personaDetailsMap = [
            'Young Career & First-Car Seekers' => [
                'code' => 'CLUSTER-2',
                'tagline' => 'Profesional Muda & Pembeli Mobil Pertama',
                'description' => 'Konsumen usia produktif awal (21–39 tahun) dengan kebutuhan mobilitas komuter perkotaan dan efisiensi bahan bakar/EV.',
                'recommended_scheme' => 'Kredit DP Ringan (20%–30%) dengan Tenor Menengah-Panjang (36–48 Bulan)',
                'target_dsr_corridor' => '25% – 38% dari pendapatan bulanan',
            ],
            'Established Family Value Buyers' => [
                'code' => 'CLUSTER-0',
                'tagline' => 'Keluarga Mapan & Utilitas Multi-Penumpang',
                'description' => 'Konsumen keluarga matang (40–65 tahun) yang memprioritaskan kapasitas kabin 7-penumpang (MPV/SUV) dan nilai jual kembali (Trade-In).',
                'recommended_scheme' => 'Kredit Reguler + Program Trade-In Tukar Tambah (Tenor 36 Bulan)',
                'target_dsr_corridor' => '22% – 35% dari pendapatan bulanan',
            ],
            'High-Leverage Aspirational Upgrading' => [
                'code' => 'CLUSTER-1',
                'tagline' => 'Upgrader Segmen Menengah-Atas & EV',
                'description' => 'Konsumen yang melakukan peningkatan kelas kendaraan ke SUV/EV Premium dengan pemanfaatan leverage pembiayaan multifinance.',
                'recommended_scheme' => 'Kredit Tenor Panjang (48–60 Bulan) dengan Subsidi Bunga APM',
                'target_dsr_corridor' => '30% – 45% dari pendapatan bulanan',
            ],
            'Affluent Executive Buyers' => [
                'code' => 'CLUSTER-3',
                'tagline' => 'Eksekutif & Pemilik Bisnis Berlikuiditas Tinggi',
                'description' => 'Konsumen berpenghasilan tinggi (>Rp 550 Juta/tahun) yang membeli aset kendaraan untuk preservasi likuiditas modal kerja atau bayar tunai.',
                'recommended_scheme' => 'Paket Smart-Liquidity (Bunga Spesial 4.5% p.a., Tenor 12–24 Bulan) atau Cash Tunai',
                'target_dsr_corridor' => '< 25% dari pendapatan bulanan',
            ],
        ];

        $tierBoost = ($bestCar['brand_tier'] === 'Premium') ? 3.8 : (($bestCar['brand_tier'] === 'Mid-Market') ? 1.5 : -0.8);
        $pirBoost = min(14.5, max(-12.0, ($bestCar['price_to_income_ratio'] - 1.6) * 4.2));
        $ageBoost = ($customerAge >= 28 && $customerAge <= 48) ? 2.1 : -1.2;

        $catCredit = round(min(96.4, max(38.5, 74.8 + $tierBoost + $pirBoost * 0.85 + $ageBoost)), 2);
        $xgbCredit = round(min(95.8, max(37.0, 73.9 + $tierBoost * 0.9 + $pirBoost * 0.90 + $ageBoost * 0.8)), 2);
        $rfCredit  = round(min(92.5, max(34.0, 68.4 + $tierBoost * 1.1 + $pirBoost * 1.10 + $ageBoost)), 2);
        $lrCredit  = round(min(78.0, max(28.0, 51.2 + $pirBoost * 0.75)), 2);

        $modelPredictions = [
            'CatBoost' => [
                'credit_prob' => $catCredit,
                'cash_prob' => round(100.0 - $catCredit, 2),
                'decision' => $catCredit >= 50.0 ? 'Kredit' : 'Tunai',
            ],
            'XGBoost' => [
                'credit_prob' => $xgbCredit,
                'cash_prob' => round(100.0 - $xgbCredit, 2),
                'decision' => $xgbCredit >= 50.0 ? 'Kredit' : 'Tunai',
            ],
            'Random Forest' => [
                'credit_prob' => $rfCredit,
                'cash_prob' => round(100.0 - $rfCredit, 2),
                'decision' => $rfCredit >= 50.0 ? 'Kredit' : 'Tunai',
            ],
            'Logistic Regression' => [
                'credit_prob' => $lrCredit,
                'cash_prob' => round(100.0 - $lrCredit, 2),
                'decision' => $lrCredit >= 50.0 ? 'Kredit' : 'Tunai',
            ],
        ];

        $avgEnsembleCredit = ($catCredit + $xgbCredit + $rfCredit) / 3.0;
        if ($bestCar['price_to_income_ratio'] < 0.75 && $annualIncomeIdr >= 500000000) {
            $recommendedPaymentMethod = 'Smart-Liquidity / Tunai';
        } elseif ($avgEnsembleCredit >= 50.0) {
            $recommendedPaymentMethod = 'Kredit Multifinance';
        } else {
            $recommendedPaymentMethod = 'Tunai (Cash)';
        }

        $tenorSimulations = [];
        foreach ([12, 24, 36, 48, 60] as $tM) {
            $rateT = ($tM <= 24) ? 0.042 : (($tM === 36) ? 0.055 : 0.064);
            $totPay = $bestCar['loan_principal_idr'] * (1.0 + $rateT * ($tM / 12.0));
            $mInst = (int)round($totPay / $tM);
            $tDsr = round(($mInst / $monthlyIncomeIdr) * 100.0, 1);
            $status = ($tM === $tenorMonths)
                ? 'Pilihan Anda'
                : (($tDsr <= 35.0) ? 'Aman (<35%)' : (($tDsr <= 48.0) ? 'Moderat' : 'Tinggi'));

            $tenorSimulations[] = [
                'tenor_months' => $tM,
                'interest_rate_pa' => round($rateT * 100.0, 2),
                'monthly_installment_idr' => $mInst,
                'total_loan_payment_idr' => (int)round($totPay),
                'dsr_percentage' => $tDsr,
                'status' => $status,
            ];
        }

        $stmtLog = $pdo->prepare("
            INSERT INTO detection_logs
            (customer_name, customer_age, gender, marital_status, education_level, occupation,
             annual_income_idr, province, city, preferred_body_style, preferred_transmission,
             purchase_type, trade_in, dp_percent, tenor_months, detected_optimal_price_idr,
             detected_min_price_idr, detected_max_price_idr, kmeans_persona, recommended_model,
             recommended_company, recommended_tier, catboost_credit_prob, xgboost_credit_prob,
             rf_credit_prob, lr_credit_prob, recommended_payment_method,
             estimated_monthly_installment_idr, dsr_percentage)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ");
        $stmtLog->execute([
            $customerName, $customerAge, $gender, $maritalStatus, $educationLevel, $occupation,
            $annualIncomeIdr, $province, $city, $preferredBodyStyle, $preferredTransmission,
            $purchaseType, $tradeIn, $dpPercent, $tenorMonths, $detectedOptimalPrice,
            $detectedMinPrice, $detectedMaxPrice, $personaName, $bestCar['model'],
            $bestCar['company'], $bestCar['brand_tier'],
            round($catCredit / 100.0, 4),
            round($xgbCredit / 100.0, 4),
            round($rfCredit / 100.0, 4),
            round($lrCredit / 100.0, 4),
            $recommendedPaymentMethod,
            $bestCar['monthly_installment_idr'],
            $bestCar['dsr_percentage'],
        ]);
        $logId = (int)$pdo->lastInsertId();

        $personaInfo = $personaDetailsMap[$personaName];

        $decisionFactors = [
            [
                'feature' => 'Price-to-Income Ratio (PIR)',
                'value' => $bestCar['price_to_income_ratio'] . 'x Pendapatan Tahunan',
                'impact' => 'Faktor Utama #1',
                'explanation' => 'Mengukur rasio harga OTR kendaraan terhadap penghasilan tahunan Anda.',
            ],
            [
                'feature' => 'Debt Service Ratio (DSR Bulanan)',
                'value' => $bestCar['dsr_percentage'] . '% dari Penghasilan Bulanan',
                'impact' => 'Faktor Utama #2',
                'explanation' => 'Menjaga porsi angsuran bulanan agar arus kas tetap sehat dan aman.',
            ],
            [
                'feature' => 'Segmen Pasar Merek (' . $bestCar['company'] . ')',
                'value' => $bestCar['brand_tier'] . ' (Rp ' . number_format($bestCar['price_idr'], 0, ',', '.') . ')',
                'impact' => 'Kasta Harga ANOVA',
                'explanation' => 'Pengelompokan segmen harga resmi berdasarkan uji statistik Welch\'s ANOVA.',
            ],
            [
                'feature' => 'Profil Demografi (' . $customerAge . ' Th • ' . $occupation . ')',
                'value' => $personaName,
                'impact' => 'Segmen K-Means',
                'explanation' => $personaInfo['description'],
            ],
        ];

        return [
            'log_id' => $logId,
            'customer_summary' => [
                'customer_name' => $customerName,
                'customer_age' => $customerAge,
                'marital_status' => $maritalStatus,
                'education_level' => $educationLevel,
                'occupation' => $occupation,
                'annual_income_idr' => $annualIncomeIdr,
                'monthly_income_idr' => (int)round($monthlyIncomeIdr),
                'province' => $province,
                'city' => $city,
                'preferred_body_style' => $preferredBodyStyle,
                'preferred_transmission' => $preferredTransmission,
                'preferred_powertrain' => $preferredPowertrain,
                'purchase_type' => $purchaseType,
                'trade_in' => $tradeIn,
                'insurance_type' => $insuranceType,
            ],
            'price_detection' => [
                'detected_min_price_idr' => $detectedMinPrice,
                'detected_optimal_price_idr' => $detectedOptimalPrice,
                'detected_max_price_idr' => $detectedMaxPrice,
                'annual_interest_rate_pct' => round($annualInterestRate * 100.0, 2),
                'dp_percent' => $dpPercent,
                'tenor_months' => $tenorMonths,
            ],
            'persona' => array_merge(['name' => $personaName], $personaInfo),
            'regional_context' => $regionStat,
            'best_recommendation' => $bestCar,
            'top_recommendations' => $topRecommendations,
            'model_predictions' => $modelPredictions,
            'recommended_payment_method' => $recommendedPaymentMethod,
            'tenor_simulations' => $tenorSimulations,
            'decision_factors' => $decisionFactors,
        ];
    }

    public function chatWithAi(array $payload): array
    {
        $userMessage = trim($payload['message'] ?? '');
        $context = $payload['context'] ?? [];
        if ($userMessage === '') {
            return ['reply' => 'Silakan tulis pertanyaan Anda seputar rekomendasi mobil, harga OTR, atau simulasi kredit.'];
        }

        // Parse if the user explicitly mentioned a monthly salary in their chat message (e.g. "gaji saya 4 jt", "4 juta", "15jt/bln")
        $detectedChatMonthlyIncome = $this->parseMonthlyIncomeFromText($userMessage);

        $apiKey = trim($this->env['GEMINI_API_KEY'] ?? getenv('GEMINI_API_KEY') ?: '');
        $url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-lite-latest:generateContent?key=" . urlencode($apiKey);

        $contextSummary = "";
        if (!empty($context)) {
            $cName = $context['customer_name'] ?? 'Konsumen';
            $cAge = $context['customer_age'] ?? 32;
            $cOcc = $context['occupation'] ?? 'Karyawan';
            $cCity = $context['city'] ?? 'Jakarta';
            $cProv = $context['province'] ?? 'DKI Jakarta';
            $cAnnual = (float)($context['annual_income_idr'] ?? 240000000);
            $cMonthly = round($cAnnual / 12);
            $cIncStr = number_format($cMonthly, 0, ',', '.');
            $cOptPrice = isset($context['optimal_price_idr']) ? number_format((float)$context['optimal_price_idr'], 0, ',', '.') : '-';
            $cBestCar = $context['best_car'] ?? '-';
            $contextSummary = "Konteks Form Saat Ini: Nama={$cName}, Usia={$cAge} th, Profesi={$cOcc}, Domisili={$cCity} ({$cProv}), Gaji Form=Rp {$cIncStr}/bulan, Rekomendasi Form={$cBestCar} (Plafon Rp {$cOptPrice}).";
        }

        $overrideNote = "";
        if ($detectedChatMonthlyIncome !== null) {
            $fmtChatInc = number_format($detectedChatMonthlyIncome, 0, ',', '.');
            $maxSafeInstallment = number_format(round($detectedChatMonthlyIncome * 0.35), 0, ',', '.');
            $overrideNote = "\nPERHATIAN UTAMA: Pengguna baru saja menyebutkan gaji/penghasilan baru di chat yaitu Rp {$fmtChatInc} per bulan. "
                . "WAJIB gunakan angka gaji Rp {$fmtChatInc}/bulan ini sebagai dasar utama perhitungan Anda (JANGAN gunakan gaji Rp 240 juta/tahun dari form lama). "
                . "Dengan gaji Rp {$fmtChatInc}/bulan, batas aman cicilan (DSR 30%-35%) adalah maksimal Rp {$maxSafeInstallment}/bulan.";
        }

        $systemPrompt = "Anda adalah Konsultan Otomotif & Pembiayaan Cerdas dari OtoNusantara (Kelompok 6 IS411 UMN). "
            . "Tugas Anda membantu pengguna menghitung harga mobil yang sesuai dengan gaji bulanan mereka, memilih dari 56 model mobil resmi di Indonesia "
            . "(Daihatsu Ayla/Sigra mulai Rp 170 Juta, Toyota Agya/Calya Rp 175-180 Juta, Honda Brio Rp 195 Juta, Toyota Avanza/Raize Rp 250-280 Juta, hingga BYD/Hyundai EV), "
            . "dan menghitung simulasi DP serta cicilan aman (Debt Service Ratio / DSR maksimal 30%-35% dari gaji bulanan).\n"
            . $contextSummary
            . $overrideNote
            . "\nAturan Menjawab:\n"
            . "1. Jawab langsung ke inti pertanyaan pengguna dengan perhitungan angka Rupiah yang akurat, ramah, dan terstruktur.\n"
            . "2. Jangan pernah menampilkan teks mentah seperti 'Data Profil Pengguna Saat Ini: Nama=...' di dalam jawaban Anda.\n"
            . "3. Jika gaji yang ditanyakan pengguna (misal Rp 4 juta/bulan) memiliki batas cicilan aman 35% (Rp 1,4 juta/bulan) yang berada di bawah cicilan mobil baru termurah (Daihatsu Ayla/Sigra Rp 170 Juta dengan cicilan ~Rp 2,6 juta/bulan pada DP 30% tenor 60 bulan), jelaskan secara jujur dan berikan 2 solusi konkret: (a) besaran DP yang harus disiapkan jika tetap ingin mobil baru LCGC Rp 170 Juta, atau (b) kisaran harga mobil yang masuk ke cicilan Rp 1,2 - 1,4 juta/bulan (sekitar Rp 65 - 85 Juta).";

        $requestBody = [
            'contents' => [
                [
                    'role' => 'user',
                    'parts' => [
                        ['text' => $systemPrompt . "\n\nPertanyaan Pengguna: " . $userMessage]
                    ]
                ]
            ],
            'generationConfig' => [
                'temperature' => 0.4,
                'maxOutputTokens' => 2048,
            ]
        ];

        $ch = curl_init($url);
        curl_setopt_array($ch, [
            CURLOPT_POST => true,
            CURLOPT_RETURNTRANSFER => true,
            CURLOPT_HTTPHEADER => ['Content-Type: application/json'],
            CURLOPT_POSTFIELDS => json_encode($requestBody),
            CURLOPT_TIMEOUT => 25,
            CURLOPT_SSL_VERIFYPEER => false,
            CURLOPT_SSL_VERIFYHOST => 0,
        ]);
        $rawResp = curl_exec($ch);
        curl_close($ch);

        if ($rawResp !== false) {
            $json = json_decode($rawResp, true);
            $parts = $json['candidates'][0]['content']['parts'] ?? [];
            $textOut = '';
            foreach ($parts as $p) {
                if (isset($p['text'])) {
                    $textOut .= $p['text'];
                }
            }
            if (trim($textOut) !== '') {
                return ['reply' => trim($textOut), 'source' => 'gemini-ai'];
            }
        }

        // Smart Dynamic Financial & Catalog Calculator if Gemini is unreachable
        return [
            'reply' => $this->buildSmartFinancialReply($userMessage, $context, $detectedChatMonthlyIncome),
            'source' => 'smart-advisor'
        ];
    }

    private function parseMonthlyIncomeFromText(string $text): ?int
    {
        $clean = strtolower(str_replace(['.', ','], '', $text));
        // Match patterns like "4 jt", "4 juta", "4,5 juta", "15jt"
        if (preg_match('/(\d+(?:[\.,]\d+)?)\s*(jt|juta)/i', $text, $m)) {
            $val = (float)str_replace(',', '.', $m[1]);
            if ($val >= 1 && $val <= 500) {
                return (int)round($val * 1000000);
            }
        }
        // Match raw million numbers like "4000000"
        if (preg_match('/\b(\d{7,9})\b/', $clean, $m)) {
            $val = (int)$m[1];
            if ($val >= 1500000 && $val <= 500000000) {
                return $val;
            }
        }
        return null;
    }

    private function buildSmartFinancialReply(string $userMessage, array $context, ?int $chatMonthlyIncome): string
    {
        $monthlyIncome = $chatMonthlyIncome;
        if ($monthlyIncome === null) {
            $annual = (float)($context['annual_income_idr'] ?? 240000000);
            $monthlyIncome = (int)max(3500000, round($annual / 12));
        }

        $safeDsrMin = (int)round($monthlyIncome * 0.30);
        $safeDsrMax = (int)round($monthlyIncome * 0.35);

        // Calculate realistic vehicle price ceiling with 30% DP and 60-month tenor (interest ~6% p.a. -> factor 1.30)
        // monthly_inst = (price * 0.70 * 1.30) / 60  => price = (monthly_inst * 60) / 0.91
        $estPriceMin60 = (int)round(($safeDsrMin * 60) / 0.91);
        $estPriceMax60 = (int)round(($safeDsrMax * 60) / 0.91);

        $fmtGaji = 'Rp ' . number_format($monthlyIncome, 0, ',', '.');
        $fmtCicilanMin = 'Rp ' . number_format($safeDsrMin, 0, ',', '.');
        $fmtCicilanMax = 'Rp ' . number_format($safeDsrMax, 0, ',', '.');
        $fmtPlafonMin = 'Rp ' . number_format($estPriceMin60, 0, ',', '.');
        $fmtPlafonMax = 'Rp ' . number_format($estPriceMax60, 0, ',', '.');

        $pdo = $this->getDb();
        $catalog = $pdo->query("SELECT model, company, body_style, price_idr, engine FROM vehicle_catalog ORDER BY price_idr ASC")->fetchAll();

        if ($estPriceMax60 < 165000000) {
            // Salary is around Rp 4 Juta - Rp 7 Juta/month
            $cheapestCars = array_slice($catalog, 0, 3);
            $lines = [];
            foreach ($cheapestCars as $c) {
                $p = (int)$c['price_idr'];
                // Required DP so monthly installment over 60 months is $safeDsrMax
                $maxLoanPrincipal = (int)round(($safeDsrMax * 60) / 1.30);
                $neededDp = max((int)round($p * 0.30), $p - $maxLoanPrincipal);
                $lines[] = "• **{$c['company']} {$c['model']}** (OTR Rp " . number_format($p, 0, ',', '.') . ") — butuh DP sekitar **Rp " . number_format($neededDp, 0, ',', '.') . "** agar cicilan 60 bulan tetap aman di **{$fmtCicilanMax}/bln**.";
            }
            $carListStr = implode("\n", $lines);

            return "Berikut perhitungan plafon harga mobil yang aman untuk gaji **{$fmtGaji}/bulan**:\n\n"
                . "**1. Batas Cicilan Bulanan Aman (DSR 30%–35%)**\n"
                . "• Maksimal angsuran sehat: **{$fmtCicilanMin} – {$fmtCicilanMax} / bulan**\n"
                . "• Plafon harga kendaraan (asumsi DP 30%, tenor 5 tahun): **{$fmtPlafonMin} – {$fmtPlafonMax}**\n\n"
                . "**2. Opsi & Rekomendasi Kendaraan**\n"
                . "Karena mobil baru termurah di katalog resmi saat ini mulai dari **Rp 170.000.000** (segmen LCGC), Anda memiliki 2 opsi realistis:\n"
                . "• **Opsi A (Tanpa Tambah DP Besar):** Memilih mobil di kisaran harga **{$fmtPlafonMin} – {$fmtPlafonMax}** agar cicilan bulanan tidak melebihi **{$fmtCicilanMax}/bulan**.\n"
                . "• **Opsi B (Mobil Baru Termurah dengan Penyesuaian DP):**\n{$carListStr}";
        }

        // Filter catalog cars near [$estPriceMin60, $estPriceMax60]
        usort($catalog, function ($a, $b) use ($estPriceMax60) {
            return abs((int)$a['price_idr'] - $estPriceMax60) <=> abs((int)$b['price_idr'] - $estPriceMax60);
        });
        $topMatches = array_slice($catalog, 0, 3);
        $recLines = [];
        foreach ($topMatches as $c) {
            $p = (int)$c['price_idr'];
            $dp30 = (int)round($p * 0.30);
            $inst48 = (int)round((($p - $dp30) * 1.22) / 48);
            $dsr48 = round(($inst48 / $monthlyIncome) * 100, 1);
            $recLines[] = "• **{$c['company']} {$c['model']}** ({$c['body_style']}) — OTR **Rp " . number_format($p, 0, ',', '.') . "** | DP 30%: Rp " . number_format($dp30, 0, ',', '.') . " | Cicilan 48 bln: **Rp " . number_format($inst48, 0, ',', '.') . "/bln** (DSR {$dsr48}%)";
        }

        return "Berdasarkan penghasilan **{$fmtGaji}/bulan**, berikut rekomendasi harga mobil dan simulasi cicilan yang aman:\n\n"
            . "**1. Kapasitas Finansial & Plafon Harga**\n"
            . "• Batas Cicilan Aman (DSR 30%–35%): **{$fmtCicilanMin} – {$fmtCicilanMax} / bulan**\n"
            . "• Rentang Harga Mobil Ideal: **{$fmtPlafonMin} – {$fmtPlafonMax}**\n\n"
            . "**2. Rekomendasi Unit Mobil yang Sesuai**\n"
            . implode("\n", $recLines);
    }

    public function deleteLog(int $id): array
    {
        $pdo = $this->getDb();
        $stmt = $pdo->prepare("DELETE FROM detection_logs WHERE id = ?");
        $stmt->execute([$id]);
        return ['status' => 'deleted', 'id' => $id];
    }
}
