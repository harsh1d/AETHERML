document.addEventListener("DOMContentLoaded", () => {
    
    // ==========================================================================
    // Three.js 3D WebGL Globe Initialization
    // ==========================================================================
    function create3DGlobe(containerId, isLarge = false) {
        const container = document.getElementById(containerId);
        if (!container) return null;

        const scene = new THREE.Scene();
        const size = isLarge ? 240 : 120;
        const camera = new THREE.PerspectiveCamera(45, 1, 0.1, 100);
        camera.position.z = 10;

        const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
        renderer.setSize(size, size);
        renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
        container.innerHTML = "";
        container.appendChild(renderer.domElement);

        // Core Holographic Sphere (Earth)
        const geometry = new THREE.SphereGeometry(isLarge ? 3.5 : 3.5, 24, 24);
        const material = new THREE.MeshBasicMaterial({
            color: 0x00f0ff,
            wireframe: true,
            transparent: true,
            opacity: 0.35
        });
        const earth = new THREE.Mesh(geometry, material);
        scene.add(earth);

        // Dark central core to hide background wires
        const coreGeom = new THREE.SphereGeometry(isLarge ? 3.45 : 3.45, 16, 16);
        const coreMat = new THREE.MeshBasicMaterial({
            color: 0x02050e,
            transparent: true,
            opacity: 0.8
        });
        const core = new THREE.Mesh(coreGeom, coreMat);
        scene.add(core);

        // Orbits & Asteroids
        const asteroids = [];
        const numAsteroids = isLarge ? 6 : 4;
        for (let i = 0; i < numAsteroids; i++) {
            const orbitRad = 4.2 + i * (isLarge ? 0.8 : 0.6);
            
            // Orbit path line
            const pathGeom = new THREE.RingGeometry(orbitRad - 0.02, orbitRad + 0.02, 64);
            const pathMat = new THREE.MeshBasicMaterial({
                color: 0xa855f7,
                transparent: true,
                opacity: 0.1,
                side: THREE.DoubleSide
            });
            const orbitMesh = new THREE.Mesh(pathGeom, pathMat);
            orbitMesh.rotation.x = Math.random() * Math.PI;
            orbitMesh.rotation.y = Math.random() * Math.PI;
            scene.add(orbitMesh);

            // Asteroid mesh particle
            const astGeom = new THREE.SphereGeometry(isLarge ? 0.12 : 0.1, 8, 8);
            const astMat = new THREE.MeshBasicMaterial({
                color: 0xff007f,
                transparent: true,
                opacity: 0.8
            });
            const astMesh = new THREE.Mesh(astGeom, astMat);
            scene.add(astMesh);

            asteroids.push({
                mesh: astMesh,
                radius: orbitRad,
                speed: 0.008 + Math.random() * 0.015,
                angle: Math.random() * Math.PI * 2,
                rotX: orbitMesh.rotation.x,
                rotY: orbitMesh.rotation.y
            });
        }

        // Drag/rotation controls (only for the large interactive globe)
        let isDragging = false;
        let prevMousePos = { x: 0, y: 0 };

        if (isLarge) {
            container.addEventListener("mousedown", () => { isDragging = true; });
            container.addEventListener("mousemove", (e) => {
                if (isDragging) {
                    const deltaX = e.offsetX - prevMousePos.x;
                    const deltaY = e.offsetY - prevMousePos.y;
                    
                    earth.rotation.y += deltaX * 0.007;
                    earth.rotation.x += deltaY * 0.007;
                }
                prevMousePos = { x: e.offsetX, y: e.offsetY };
            });
            window.addEventListener("mouseup", () => { isDragging = false; });
        }

        // Animation Render Loop
        function draw() {
            requestAnimationFrame(draw);
            
            if (!isDragging) {
                earth.rotation.y += 0.0015;
                earth.rotation.x += 0.0005;
            }

            asteroids.forEach(a => {
                a.angle += a.speed;
                const lx = Math.cos(a.angle) * a.radius;
                const ly = Math.sin(a.angle) * a.radius;
                const pos = new THREE.Vector3(lx, ly, 0);
                pos.applyEuler(new THREE.Euler(a.rotX, a.rotY, 0));
                a.mesh.position.copy(pos);
            });

            renderer.render(scene, camera);
        }
        draw();

        return {
            setTheme: (isHazard) => {
                if (isHazard) {
                    material.color.setHex(0xff0055); // Red warning color
                    asteroids.forEach(a => a.mesh.material.color.setHex(0xff0055));
                } else {
                    material.color.setHex(0x00f0ff); // Cyan safe color
                    asteroids.forEach(a => a.mesh.material.color.setHex(0xa855f7));
                }
            }
        };
    }

    // Initialize small 3D Globe
    window.smallGlobe = create3DGlobe("globe-3d-canvas-container", false);

    // AI dynamic narrative typewriter function
    let typewriterTimeout;
    function typewriterNarrative(text) {
        const el = document.getElementById("neo-narrative-text");
        if (!el) return;
        el.innerText = "";
        clearTimeout(typewriterTimeout);
        let i = 0;
        function type() {
            if (i < text.length) {
                el.innerText += text.charAt(i);
                i++;
                typewriterTimeout = setTimeout(type, 15);
            }
        }
        type();
    }

    // Model Selector Change Loader
    const modelSelector = document.getElementById("neo-model");
    const morphLoader = document.getElementById("model-morph-loader");
    if (modelSelector && morphLoader) {
        modelSelector.addEventListener("change", () => {
            morphLoader.classList.add("active");
            setTimeout(() => {
                morphLoader.classList.remove("active");
            }, 1000);
        });
    }
    
    // ==========================================================================
    // 0. Splash Screen Loading Simulation
    // ==========================================================================
    const splashScreen = document.getElementById("splash-screen");
    const statusText = document.querySelector(".splash-status-text");
    
    const statusMessages = [
        "CONNECTING ORBITAL TELEMETRY...",
        "LOADING CLASSIFIER WEIGHTS...",
        "DECRYPTING URBAN MATRICES...",
        "SYSTEMS OPERATIONAL!"
    ];

    statusMessages.forEach((msg, idx) => {
        setTimeout(() => {
            if (statusText) statusText.innerText = msg;
        }, (idx + 1) * 500);
    });

    // Fade out splash screen after 2.5 seconds
    setTimeout(() => {
        if (splashScreen) {
            splashScreen.classList.add("fade-out");
        }
    }, 2500);

    // ==========================================================================
    // 1. Tab Navigation Logics
    // ==========================================================================
    const tabs = document.querySelectorAll(".nav-tab");
    const panels = document.querySelectorAll(".tab-panel");

    tabs.forEach(tab => {
        tab.addEventListener("click", () => {
            const targetTab = tab.getAttribute("data-tab");
            
            // Toggle active tabs
            tabs.forEach(t => t.classList.remove("active"));
            tab.classList.add("active");
            
            // Toggle active panels
            panels.forEach(panel => {
                if (panel.id === targetTab) {
                    panel.classList.add("active");
                } else {
                    panel.classList.remove("active");
                }
            });
        });
    });

    // Subtabs within Analytics Hub
    const subtabs = document.querySelectorAll(".subtab-btn");
    const subpanels = document.querySelectorAll(".subtab-panel");

    subtabs.forEach(subtab => {
        subtab.addEventListener("click", () => {
            const targetSub = subtab.getAttribute("data-subtab");
            
            subtabs.forEach(st => st.classList.remove("active"));
            subtab.classList.add("active");
            
            subpanels.forEach(spanel => {
                if (spanel.id === targetSub) {
                    spanel.classList.add("active");
                } else {
                    spanel.classList.remove("active");
                }
            });
        });
    });

    // ==========================================================================
    // 2. Link Sliders and Numeric Inputs
    // ==========================================================================
    const sliderPairs = [
        { slider: "neo-magnitude", num: "neo-magnitude-num" },
        { slider: "neo-diameter-min", num: "neo-diameter-min-num" },
        { slider: "neo-diameter-max", num: "neo-diameter-max-num" },
        { slider: "neo-velocity", num: "neo-velocity-num" },
        { slider: "neo-miss", num: "neo-miss-num" },
        { slider: "rent-size", num: "rent-size-num" },
        { slider: "rent-amenities", num: "rent-amenities-num" },
        { slider: "rent-distance", num: "rent-distance-num" },
        { slider: "rent-age", num: "rent-age-num" }
    ];

    sliderPairs.forEach(pair => {
        const sliderEl = document.getElementById(pair.slider);
        const numEl = document.getElementById(pair.num);

        if (sliderEl && numEl) {
            // Slider to numeric
            sliderEl.addEventListener("input", (e) => {
                numEl.value = e.target.value;
            });

            // Numeric to slider
            numEl.addEventListener("input", (e) => {
                let val = parseFloat(e.target.value);
                const min = parseFloat(sliderEl.min);
                const max = parseFloat(sliderEl.max);

                if (isNaN(val)) return;
                
                // Enforce bounds
                if (val < min) val = min;
                if (val > max) val = max;

                sliderEl.value = val;
            });
        }
    });

    // ==========================================================================
    // 3. Counter Controls (Bed / Bath increment/decrement)
    // ==========================================================================
    const counterButtons = document.querySelectorAll(".btn-counter");

    counterButtons.forEach(btn => {
        btn.addEventListener("click", () => {
            const targetId = btn.getAttribute("data-target");
            const inputEl = document.getElementById(targetId);
            if (!inputEl) return;

            const isInc = btn.classList.contains("btn-inc");
            const step = parseFloat(btn.getAttribute("data-step") || "1");
            const min = parseFloat(inputEl.min || "0");
            const max = parseFloat(inputEl.max || "10");
            
            let currentVal = parseFloat(inputEl.value);
            
            if (isInc) {
                currentVal = Math.min(currentVal + step, max);
            } else {
                currentVal = Math.max(currentVal - step, min);
            }

            inputEl.value = currentVal;
        });
    });

    // ==========================================================================
    // 4. API Request: NEO Classification
    // ==========================================================================
    const formNeo = document.getElementById("form-neo");
    const neoPlaceholder = document.getElementById("neo-placeholder");
    const neoResult = document.getElementById("neo-result");

    formNeo.addEventListener("submit", async (e) => {
        e.preventDefault();
        
        // Load inputs
        const requestData = {
            absolute_magnitude: parseFloat(document.getElementById("neo-magnitude").value),
            est_diameter_min: parseFloat(document.getElementById("neo-diameter-min").value),
            est_diameter_max: parseFloat(document.getElementById("neo-diameter-max").value),
            relative_velocity: parseFloat(document.getElementById("neo-velocity").value),
            miss_distance: parseFloat(document.getElementById("neo-miss").value),
            model_type: document.getElementById("neo-model").value
        };

        // UI Loading State
        const submitBtn = formNeo.querySelector(".btn-submit");
        const originalBtnText = submitBtn.innerHTML;
        submitBtn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Processing...`;
        submitBtn.disabled = true;

        try {
            const response = await fetch("/api/predict/neo", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(requestData)
            });

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.detail || "Server error");
            }

            const data = await response.json();
            
            // Render results
            neoPlaceholder.classList.add("hide");
            neoResult.classList.remove("hide");

            const statusCard = document.getElementById("neo-status-card");
            const statusIcon = document.getElementById("neo-status-icon");
            const statusBadgeText = document.getElementById("neo-status-text");
            const statusDesc = document.getElementById("neo-status-desc");
            const modelUsed = document.getElementById("neo-res-model");
            const probText = document.getElementById("neo-probability-val");
            const gaugeFill = document.getElementById("neo-gauge-fill");

            const globeTarget = document.getElementById("globe-threat-target");
            const scanner = document.querySelector(".globe-scanner");

            // Status configuration
            if (data.is_hazardous) {
                statusCard.className = "status-alert hazardous";
                statusIcon.className = "fa-solid fa-triangle-exclamation";
                statusBadgeText.innerText = "HAZARDOUS THREAT";
                statusDesc.innerText = "WARNING: Object coordinates are classified as potentially hazardous to Earth orbital paths.";
                gaugeFill.style.stroke = "var(--accent-rose)";

                if (globeTarget) globeTarget.classList.add("active");
                if (scanner) {
                    scanner.style.background = "conic-gradient(from 0deg, rgba(248, 113, 113, 0.15) 0deg, transparent 90deg)";
                }
                if (window.smallGlobe) window.smallGlobe.setTheme(true);
            } else {
                statusCard.className = "status-alert safe";
                statusIcon.className = "fa-solid fa-circle-check";
                statusBadgeText.innerText = "SAFE / CLEAR";
                statusDesc.innerText = "Orbital path is clear of major hazardous impact projections.";
                gaugeFill.style.stroke = "var(--accent-purple)";

                if (globeTarget) globeTarget.classList.remove("active");
                if (scanner) {
                    scanner.style.background = "conic-gradient(from 0deg, rgba(34, 211, 238, 0.12) 0deg, transparent 90deg)";
                }
                if (window.smallGlobe) window.smallGlobe.setTheme(false);
            }

            // AI dynamic typewriter narrative assistant explanation
            const absoluteMagnitude = parseFloat(document.getElementById("neo-magnitude").value);
            const missDistance = parseFloat(document.getElementById("neo-miss").value);
            const relativeVelocity = parseFloat(document.getElementById("neo-velocity").value);
            const estDiameterMax = parseFloat(document.getElementById("neo-diameter-max").value);

            let narrative = "";
            if (data.is_hazardous) {
                narrative = `Threat analysis locks target profile with absolute magnitude ${absoluteMagnitude} and estimated maximum diameter ${estDiameterMax.toFixed(2)} km. Relative velocity registers at ${relativeVelocity.toLocaleString()} km/h. Miss distance is critical at ${missDistance.toFixed(4)} AU, exceeding safe margins. Immediate alert protocols recommended for orbital intersection grids.`;
            } else {
                narrative = `Object telemetry reports magnitude ${absoluteMagnitude} and diameter ${estDiameterMax.toFixed(2)} km. Miss distance registers clear at ${missDistance.toFixed(4)} AU. No critical intersection vectors detected. Orbit verified nominal by ${requestData.model_type.toUpperCase().replace("_", " ")} classification topology.`;
            }
            typewriterNarrative(narrative);

            // Gauge stroke fill animation:
            // Arc perimeter is approx 125.6. Offset 125.6 = 0%, Offset 0 = 100%
            const percent = data.probability;
            const strokeOffset = 125.6 * (1 - percent);
            gaugeFill.style.strokeDashoffset = strokeOffset;

            // Probability text
            probText.innerText = `${(percent * 100).toFixed(1)}%`;
            modelUsed.innerText = requestData.model_type.toUpperCase().replace("_", " ");

        } catch (err) {
            alert(`Classification Error: ${err.message}`);
        } finally {
            submitBtn.innerHTML = originalBtnText;
            submitBtn.disabled = false;
        }
    });

    // ==========================================================================
    // 5. API Request: House Rent Valuation
    // ==========================================================================
    const formRent = document.getElementById("form-rent");
    const rentPlaceholder = document.getElementById("rent-placeholder");
    const rentResult = document.getElementById("rent-result");

    formRent.addEventListener("submit", async (e) => {
        e.preventDefault();

        // Load inputs
        const requestData = {
            location: document.getElementById("rent-location").value,
            size_sqft: parseFloat(document.getElementById("rent-size").value),
            bedrooms: parseInt(document.getElementById("rent-bedrooms").value),
            bathrooms: parseFloat(document.getElementById("rent-bathrooms").value),
            amenities_count: parseInt(document.getElementById("rent-amenities").value),
            distance_to_center_miles: parseFloat(document.getElementById("rent-distance").value),
            age_years: parseInt(document.getElementById("rent-age").value),
            model_type: document.getElementById("rent-model").value
        };

        // UI Loading State
        const submitBtn = formRent.querySelector(".btn-submit");
        const originalBtnText = submitBtn.innerHTML;
        submitBtn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Estimating...`;
        submitBtn.disabled = true;

        try {
            const response = await fetch("/api/predict/rent", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(requestData)
            });

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.detail || "Server error");
            }

            const data = await response.json();

            // Render results
            rentPlaceholder.classList.add("hide");
            rentResult.classList.remove("hide");

            const priceVal = document.getElementById("rent-price-val");
            const modelUsed = document.getElementById("rent-res-model");
            
            // Populate factors summary card
            document.getElementById("rent-breakdown-loc").innerText = requestData.location;
            document.getElementById("rent-breakdown-size").innerText = `${requestData.size_sqft} sqft`;
            document.getElementById("rent-breakdown-bedbath").innerText = `${requestData.bedrooms} Bed / ${requestData.bathrooms} Bath`;
            document.getElementById("rent-breakdown-dist").innerText = `${requestData.distance_to_center_miles} miles`;

            modelUsed.innerText = `${requestData.model_type.toUpperCase().replace(/_/g, " ")}`;

            // Animate Price numerical counter rollup
            animatePriceRollup(data.estimated_rent, priceVal);

        } catch (err) {
            alert(`Valuation Error: ${err.message}`);
        } finally {
            submitBtn.innerHTML = originalBtnText;
            submitBtn.disabled = false;
        }
    });

    // Helper function to roll up prices
    function animatePriceRollup(targetVal, element) {
        let currentVal = 0;
        const duration = 800; // ms
        const start = performance.now();

        function update(now) {
            const elapsed = now - start;
            const progress = Math.min(elapsed / duration, 1);
            
            // Ease-out quadratic
            const easeProgress = progress * (2 - progress);
            currentVal = easeProgress * targetVal;
            
            element.innerText = `$${currentVal.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;

            if (progress < 1) {
                requestAnimationFrame(update);
            } else {
                element.innerText = `$${targetVal.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
            }
        }
        requestAnimationFrame(update);
    }

    // ==========================================================================
    // 6. Reset Forms Handlers
    // ==========================================================================
    document.getElementById("btn-reset-neo").addEventListener("click", () => {
        formNeo.reset();
        sliderPairs.forEach(pair => {
            if (pair.slider.startsWith("neo")) {
                const s = document.getElementById(pair.slider);
                const n = document.getElementById(pair.num);
                n.value = s.value = s.defaultValue || s.value;
            }
        });
        neoPlaceholder.classList.remove("hide");
        neoResult.classList.add("hide");

        // Reset Globe
        const globeTarget = document.getElementById("globe-threat-target");
        const scanner = document.querySelector(".globe-scanner");
        if (globeTarget) globeTarget.classList.remove("active");
        if (scanner) {
            scanner.style.background = "conic-gradient(from 0deg, rgba(34, 211, 238, 0.12) 0deg, transparent 90deg)";
        }
        if (window.smallGlobe) window.smallGlobe.setTheme(false);
    });

    document.getElementById("btn-reset-rent").addEventListener("click", () => {
        formRent.reset();
        // Reset manual counters
        document.getElementById("rent-bedrooms").value = 2;
        document.getElementById("rent-bathrooms").value = 1.5;
        
        sliderPairs.forEach(pair => {
            if (pair.slider.startsWith("rent")) {
                const s = document.getElementById(pair.slider);
                const n = document.getElementById(pair.num);
                n.value = s.value = s.defaultValue || s.value;
            }
        });
        rentPlaceholder.classList.remove("hide");
        rentResult.classList.add("hide");
    });

    // ==========================================================================
    // 7. Load Analytics Metrics Matrices
    // ==========================================================================
    async function loadMetrics() {
        const neoTbody = document.querySelector("#neo-metrics-table tbody");
        const rentTbody = document.querySelector("#rent-metrics-table tbody");

        try {
            const response = await fetch("/api/metrics");
            if (!response.ok) throw new Error("Could not fetch metrics database.");
            const data = await response.json();

            // 1. Populate NEO Table
            if (data.neo && data.neo.length > 0) {
                neoTbody.innerHTML = "";
                data.neo.forEach(row => {
                    const tr = document.createElement("tr");
                    tr.innerHTML = `
                        <td style="font-weight:700;">${row.Model}</td>
                        <td>${(row.Accuracy * 100).toFixed(1)}%</td>
                        <td>${(row.Precision * 100).toFixed(1)}%</td>
                        <td style="font-weight:700; color:var(--accent-purple);">${(row.Recall * 100).toFixed(1)}%</td>
                        <td>${(row["F1-Score"] * 100).toFixed(1)}%</td>
                        <td>${(row["ROC AUC"] || row.ROC_AUC).toFixed(3)}</td>
                    `;
                    neoTbody.appendChild(tr);
                });
            } else {
                neoTbody.innerHTML = `<tr><td colspan="6" class="text-center text-muted">No NEO metrics available. Run data pipeline.</td></tr>`;
            }

            // 2. Populate Rent Table
            if (data.rent && data.rent.length > 0) {
                rentTbody.innerHTML = "";
                data.rent.forEach(row => {
                    const tr = document.createElement("tr");
                    tr.innerHTML = `
                        <td style="font-weight:700;">${row.Model}</td>
                        <td>$${row.MAE.toFixed(2)}</td>
                        <td>${Math.round(row.MSE).toLocaleString()}</td>
                        <td>$${row.RMSE.toFixed(2)}</td>
                        <td style="font-weight:700; color:var(--accent-emerald);">${(row["R2 Score"] || row.R2_Score).toFixed(4)}</td>
                    `;
                    rentTbody.appendChild(tr);
                });
            } else {
                rentTbody.innerHTML = `<tr><td colspan="5" class="text-center text-muted">No Rent metrics available. Run data pipeline.</td></tr>`;
            }

        } catch (err) {
            console.error("Metrics load failure:", err);
            neoTbody.innerHTML = `<tr><td colspan="6" class="text-center text-danger">Error loading evaluation metrics.</td></tr>`;
            rentTbody.innerHTML = `<tr><td colspan="5" class="text-center text-danger">Error loading evaluation metrics.</td></tr>`;
        }
    }

    // ==========================================================================
    // 8. Interactive Globe Modal Logic
    // ==========================================================================
    const globeWrapper = document.querySelector(".globe-wrapper");
    const globeModal = document.getElementById("globe-modal");
    const closeGlobeBtn = document.getElementById("close-globe-modal");
    const hotspots = document.querySelectorAll(".globe-hotspot");
    const largeTarget = document.getElementById("large-globe-target");

    // Check threat state helper
    function isSystemHazardous() {
        const statusCard = document.getElementById("neo-status-card");
        return statusCard && statusCard.classList.contains("hazardous");
    }

    // Modal Open Handler
    if (globeWrapper) {
        globeWrapper.addEventListener("click", () => {
            if (!globeModal) return;
            globeModal.classList.add("active");
            
            const isHazard = isSystemHazardous();
            
            // Lazy load the large interactive 3D WebGL globe
            window.largeGlobe = create3DGlobe("globe-3d-canvas-container-large", true);
            if (window.largeGlobe) {
                window.largeGlobe.setTheme(isHazard);
            }
            
            const largeScanner = document.querySelector(".globe-scanner.large");
            
            if (isHazard) {
                if (largeScanner) {
                    largeScanner.style.background = "conic-gradient(from 0deg, rgba(248, 113, 113, 0.15) 0deg, transparent 90deg)";
                }
                // Activate threat hotspots
                hotspots.forEach(h => h.classList.add("active"));
            } else {
                if (largeScanner) {
                    largeScanner.style.background = "conic-gradient(from 0deg, rgba(34, 211, 238, 0.12) 0deg, transparent 90deg)";
                }
                // Set default hotspot visual state
                hotspots.forEach(h => h.classList.remove("active"));
            }

            // Click the first hotspot automatically to initialize telemetry panel
            const firstHotspot = document.querySelector('.globe-hotspot[data-id="1"]');
            if (firstHotspot) firstHotspot.click();
        });
    }

    // Modal Close Handlers
    if (closeGlobeBtn) {
        closeGlobeBtn.addEventListener("click", () => {
            globeModal.classList.remove("active");
        });
    }

    if (globeModal) {
        globeModal.addEventListener("click", (e) => {
            if (e.target === globeModal) {
                globeModal.classList.remove("active");
            }
        });
    }

    // Hotspot Data Map
    const hotspotData = {
        "1": {
            name: "Atlantic Grid 1A",
            coords: "24.3218° N, 48.2045° W",
            craterSafe: "0.0 km (None)",
            craterHazard: "8.4 km",
            riskSafe: "NOMINAL (SAFE)",
            riskHazard: "CRITICAL COLLISION THREAT",
            riskClassSafe: "text-success",
            riskClassHazard: "text-danger"
        },
        "2": {
            name: "Eurasia Sector 4C",
            coords: "55.7558° N, 37.6173° E",
            craterSafe: "0.0 km (None)",
            craterHazard: "12.1 km",
            riskSafe: "NOMINAL (SAFE)",
            riskHazard: "CRITICAL IMPACT DETECTED",
            riskClassSafe: "text-success",
            riskClassHazard: "text-danger"
        },
        "3": {
            name: "Pacific Grid 7F",
            coords: "-12.4512° S, -145.3120° W",
            craterSafe: "0.0 km (None)",
            craterHazard: "6.2 km",
            riskSafe: "NOMINAL (SAFE)",
            riskHazard: "OCEANIC IMPACT RISK (MED)",
            riskClassSafe: "text-success",
            riskClassHazard: "text-accent"
        }
    };

    // Hotspot Click Handler
    hotspots.forEach(hotspot => {
        hotspot.addEventListener("click", () => {
            // Toggle active hotspot border
            hotspots.forEach(h => h.style.borderColor = "#fff");
            hotspot.style.borderColor = "var(--accent-purple)";

            const hotspotId = hotspot.getAttribute("data-id");
            const data = hotspotData[hotspotId];
            if (!data) return;

            // Move target pointer to clicked hotspot style positions
            if (largeTarget) {
                largeTarget.style.top = hotspot.style.top;
                largeTarget.style.left = hotspot.style.left;
                largeTarget.style.opacity = 1;
            }

            // Detect current state
            const isHazard = isSystemHazardous();

            // Update Telemetry Panel
            document.getElementById("tel-target").innerText = data.name;
            document.getElementById("tel-coords").innerText = data.coords;

            const riskEl = document.getElementById("tel-risk");
            const radiusEl = document.getElementById("tel-radius");

            if (isHazard) {
                riskEl.innerText = data.riskHazard;
                riskEl.className = `stat-value ${data.riskClassHazard}`;
                radiusEl.innerText = data.craterHazard;
            } else {
                riskEl.innerText = data.riskSafe;
                riskEl.className = `stat-value ${data.riskClassSafe}`;
                radiusEl.innerText = data.craterSafe;
            }

            // Print Terminal Logs
            writeTerminalLogs(data.name, data.coords, isHazard);
        });
    });

    // Simulated terminal typewriter logging output
    function writeTerminalLogs(target, coords, isHazard) {
        const logBox = document.getElementById("terminal-logs");
        if (!logBox) return;

        const timestamp = () => `[${new Date().toTimeString().split(' ')[0]}]`;

        const logs = isHazard ? [
            `${timestamp()} [SCANNING COORDINATES FOR LOCK...]`,
            `${timestamp()} WARNING: TARGET LOCK ENGAGED AT ${coords}`,
            `${timestamp()} CALCULATING ATMOSPHERIC ENTRY BURN FOR OBJECT...`,
            `${timestamp()} CRITICAL: BLAST RADII EXCEEDS NOMINAL PARAMETERS!`
        ] : [
            `${timestamp()} [SCANNING COORDINATES FOR LOCK...]`,
            `${timestamp()} NOMINAL SCANS SECURED AT ${coords}`,
            `${timestamp()} NO ORBIT CROSS-BOUND MATCHES FOUND.`,
            `${timestamp()} SECTOR STATUS: NOMINAL (SAFE).`
        ];

        logBox.innerHTML = "";
        logs.forEach((line, index) => {
            setTimeout(() => {
                const div = document.createElement("div");
                div.className = "log-line";
                if (isHazard && index > 0) {
                    div.className = "log-line danger";
                } else if (!isHazard && index > 1) {
                    div.className = "log-line success";
                }
                div.innerText = line;
                logBox.appendChild(div);
                logBox.scrollTop = logBox.scrollHeight;
            }, index * 180);
        });
    }

    loadMetrics();
});

// ==========================================================================
// 8. Lightbox Zoom Modals
// ==========================================================================
window.openLightbox = function(src) {
    const lightbox = document.getElementById("lightbox");
    const lightboxImg = document.getElementById("lightbox-img");
    const captionText = document.getElementById("lightbox-caption");
    
    lightbox.style.display = "flex";
    lightboxImg.src = src;
    
    // Extract title from source
    const filename = src.split("/").pop().replace(".png", "").replace(/_/g, " ");
    captionText.innerText = filename.toUpperCase();
};

window.closeLightbox = function() {
    document.getElementById("lightbox").style.display = "none";
};
