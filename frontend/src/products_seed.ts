// Extensive 100 High-Fidelity Storefront Products for full-rich catalog rendering
export interface StoreProduct {
  id: string;
  sku: string;
  name: string;
  description: string;
  categories: string[];
  price: number;
  stockQuantity: number;
  image: string;
}

const RAW_SEED_PRODUCTS: StoreProduct[] = [
  // 1. Smartphones & Mobile (1-15)
  {
    id: "prod-iphone-16-teal",
    sku: "IPHONE16-TEAL-128",
    name: "iPhone 16 (128GB, Teal Edition)",
    description: "Equipped with the ultra-fast A18 bionic chip, advanced camera control, and breathtaking titanium-alloy frame design.",
    categories: ["Electronics", "Mobile"],
    price: 799.00,
    stockQuantity: 45,
    image: "https://images.unsplash.com/photo-1592750475338-74b7b21085ab?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-iphone-16-pro",
    sku: "IPHONE16PRO-512",
    name: "iPhone 16 Pro Max (512GB, Desert Titanium)",
    description: "Pro camera system with 5x Telephoto lens, groundbreaking graphics compute speed, and advanced thermal cooling.",
    categories: ["Electronics", "Mobile"],
    price: 1399.00,
    stockQuantity: 20,
    image: "https://images.unsplash.com/photo-1616348436168-de43ad0db179?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-galaxy-s26-ultra",
    sku: "GALAXY-S26U-256",
    name: "Samsung Galaxy S26 Ultra (256GB)",
    description: "Dynamic AMOLED 2X, built-in S Pen, 200MP camera system, and smart AI live voice translation services.",
    categories: ["Electronics", "Mobile"],
    price: 1199.99,
    stockQuantity: 35,
    image: "https://images.unsplash.com/photo-1610945265064-0e34e5519bbf?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-pixel-10-pro",
    sku: "PIXEL-10P-128",
    name: "Google Pixel 10 Pro (128GB, Obsidian)",
    description: "Driven by Tensor G5 chip with ultimate Gemini AI integration. Breathtaking low-light Night Sight photography.",
    categories: ["Electronics", "Mobile"],
    price: 999.00,
    stockQuantity: 40,
    image: "https://images.unsplash.com/photo-1598327105666-5b89351aff97?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-oneplus-14-pro",
    sku: "OP14PRO-16-256",
    name: "OnePlus 14 Pro (16GB RAM, Dual SIM)",
    description: "Hasselblad Trinity Camera setup with 150W SuperVOOC flash speed-charger included in box.",
    categories: ["Electronics", "Mobile"],
    price: 849.00,
    stockQuantity: 15,
    image: "https://images.unsplash.com/photo-1565630916779-e303be97b6f5?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-nothing-phone-3",
    sku: "NOTHING-PH3-WHITE",
    name: "Nothing Phone (3) Holographic White",
    description: "Stunning glyph notification interface backlights. Transparent panel design paired with responsive lighting patterns.",
    categories: ["Electronics", "Mobile"],
    price: 649.00,
    stockQuantity: 30,
    image: "https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-rog-ultimate-9",
    sku: "ASUS-ROG9-ULT",
    name: "Asus ROG Phone 9 Ultimate",
    description: "Hardcore gaming smartphone. 185Hz refresh AMOLED, side-mounted charging port, airtriggers, and active cooling fan attachment.",
    categories: ["Electronics", "Mobile", "Gaming"],
    price: 1099.00,
    stockQuantity: 12,
    image: "https://images.unsplash.com/photo-1607604276583-eef5d076aa5f?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-moto-razr-ultra",
    sku: "MOTO-RAZR2026",
    name: "Motorola Razr Plus Foldable (2026)",
    description: "Revolutionary 4.0 inch outer display screen. Folds into a compact pocketable square with gapless zero-tease hinge.",
    categories: ["Electronics", "Mobile"],
    price: 949.00,
    stockQuantity: 18,
    image: "https://images.unsplash.com/photo-1551645121-d1034da75057?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-mag-holder-mount",
    sku: "MAGSAFE-VENT-MNT",
    name: "MagSafe Active Ventilation Car Mount",
    description: "Powerful magnetic array with active semiconductor cooling to prevent smartphone overheating on long GPS trips.",
    categories: ["Electronics", "Accessories"],
    price: 45.00,
    stockQuantity: 150,
    image: "https://images.unsplash.com/photo-1586105251261-72a756497a11?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-leather-case-ip16",
    sku: "LEATHER-IP16-BLK",
    name: "French Grain Leather MagSafe Case (IP16)",
    description: "Crafted from fine European tanned leather. Supple grip profiles with aluminum responsive camera buttons built-in.",
    categories: ["Mobile", "Accessories"],
    price: 59.99,
    stockQuantity: 80,
    image: "https://images.unsplash.com/photo-1603302576837-37561b2e2302?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-gorilla-tripod",
    sku: "G-TRIPOD-FLEX",
    name: "GorillaPod Flexible Vlog Tripod v3",
    description: "Wrappable legs with integrated ball head and quick release mount plates for phones and mirrorless rigs.",
    categories: ["Mobile", "Accessories"],
    price: 39.00,
    stockQuantity: 65,
    image: "https://images.unsplash.com/photo-1542751371-adc38448a05e?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-ring-light-pro",
    sku: "RINGLIGHT-LED-18",
    name: "Pro Studio 18\" Bi-Color LED Ring Light",
    description: "Adjustable color temperature from 3200K to 5600K. Sturdy stand and dual phone clips included.",
    categories: ["Mobile", "Accessories"],
    price: 89.00,
    stockQuantity: 50,
    image: "https://images.unsplash.com/photo-1522075469751-3a6694fb2f61?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-lens-kit-macro",
    sku: "LENS-PHN-MACROHD",
    name: "HD Xenon Mobile Clip-on Lens Kit",
    description: "Includes 120-degree wide angle, 20x micro macro details, and circular polarizing optical filters.",
    categories: ["Mobile", "Accessories"],
    price: 49.99,
    stockQuantity: 75,
    image: "https://images.unsplash.com/photo-1617005082133-548c4dd27f35?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-waterproof-sack",
    sku: "DRYSAC-WATER-PHN",
    name: "UltraSeal IPX8 Underwater Phone Pouch",
    description: "Premium touchscreen responsiveness down to 30 meters water depth. Perfect for snorkeling and rafting adventures.",
    categories: ["Mobile", "Accessories"],
    price: 19.99,
    stockQuantity: 200,
    image: "https://images.unsplash.com/photo-1546554137-f86b9593a222?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-anti-glare-shield",
    sku: "SCREEN-ARM-IP16",
    name: "9H Matte Glass Anti-Glare Screen Shield",
    description: "Prevents reflection and fingerprint oil stains while providing crystal edge protection.",
    categories: ["Mobile", "Accessories"],
    price: 14.99,
    stockQuantity: 300,
    image: "https://images.unsplash.com/photo-1585060544812-6b45742d762f?w=400&auto=format&fit=crop&q=60"
  },

  // 2. Audio Gear & Headphones (16-27)
  {
    id: "prod-anc-headphones",
    sku: "HEADPHONES-ANC-PRO",
    name: "PureSound Active Noise-Canceling Headphones",
    description: "Immersive spatial acoustics with custom hybrid audio algorithms, memory-foam contours, and deep bass support.",
    categories: ["Audio Visual", "Gadgets"],
    price: 249.00,
    stockQuantity: 22,
    image: "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-audiophile-openback",
    sku: "AUD-OPEN-HD800",
    name: "Audiophile Open-Back Studio Headphones",
    description: "Engineered with massive neodymium magnetic dynamic transducers. Wide, breathtaking natural soundstage.",
    categories: ["Audio Visual"],
    price: 499.00,
    stockQuantity: 10,
    image: "https://images.unsplash.com/photo-1618384887929-16ec33fab9ef?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-buds-live",
    sku: "BUDS-ANC-WIRELESS",
    name: "Sonos Arc Wireless Buds Pro",
    description: "Fully waterproof IPX7, dual hybrid mic array, ultra-snug silicone wingtips, and touch swipe gestures volume tuning.",
    categories: ["Audio Visual", "Gadgets"],
    price: 179.00,
    stockQuantity: 62,
    image: "https://images.unsplash.com/photo-1590658268037-6bf12165a8df?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-noise-earplugs",
    sku: "DECIBEL-LOOP-PRO",
    name: "DecibelLoop Acoustic Noise Filters",
    description: "High-fidelity earplugs reduces 18dB sound pressure safely, retaining voice crystal clarity for concerts.",
    categories: ["Audio Visual"],
    price: 29.00,
    stockQuantity: 140,
    image: "https://images.unsplash.com/photo-1608156639585-b3a032ef9689?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-studio-mic",
    sku: "MIC-SHURE-MV7X",
    name: "Studio Dynamic Cardioid USB Microphone",
    description: "Dual connect XLR & USB. Auto levels processor filters ambient fans completely for crisp streaming.",
    categories: ["Audio Visual", "Gadgets"],
    price: 199.00,
    stockQuantity: 16,
    image: "https://images.unsplash.com/photo-1590602847861-f357a9332bbc?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-boom-arm-pro",
    sku: "MIC-BOOMARM-HEAVY",
    name: "Heavy-Duty Studio Spring Boom Arm",
    description: "Internal steel balance springs with built-in clean cable guide channels and 360-degree silent rotations.",
    categories: ["Audio Visual"],
    price: 79.00,
    stockQuantity: 34,
    image: "https://images.unsplash.com/photo-1516280440614-37939bbacd6a?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-pop-filter-hd",
    sku: "POP-FILTER-MESH",
    name: "Dual-Layer Professional Mesh Pop Filter",
    description: "Prevents plosives sounds. Flexible goose-neck metal adjustment clamp anchors onto any microphone structure.",
    categories: ["Audio Visual"],
    price: 18.00,
    stockQuantity: 120,
    image: "https://images.unsplash.com/photo-1484755560695-a4c730044cf0?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-desk-speakers",
    sku: "SPK-EDIFIER-MR4",
    name: "Active Near-Field Desk Studio Monitors",
    description: "Wood cabinet structure with 4-inch fiberglass cone sub-woofers, delivering reference-grade absolute flat acoustic response.",
    categories: ["Audio Visual", "Home & Office"],
    price: 129.99,
    stockQuantity: 14,
    image: "https://images.unsplash.com/photo-1545454675-3531b543be5d?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-soundbar-dolby",
    sku: "SONOS-BEAM-ATMOS",
    name: "Sonos True Atmos 11-Driver Soundbar",
    description: "Surrounds space with detailed spatial acoustic fields. Seamless integration with Apple AirPlay 2 and TV eARC.",
    categories: ["Audio Visual"],
    price: 449.00,
    stockQuantity: 8,
    image: "https://images.unsplash.com/photo-1608248597279-f99d160bfcbc?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-subwoofer-bass",
    sku: "SONOS-SUB-MINI",
    name: "SubMini Deep Bass Acoustic Cabinet",
    description: "Dual force-canceling subwoofers prevent rattle. Deepens frequencies cleanly down to 25Hz.",
    categories: ["Audio Visual"],
    price: 299.00,
    stockQuantity: 11,
    image: "https://images.unsplash.com/photo-1589003077984-894e133dabab?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-bt-waterproof",
    sku: "JBL-FLIP-7SE",
    name: "JBL Flip Rugged Shockproof Speaker",
    description: "IP67 floating waterproof casing. Massive racetrack drivers produce high decibels and loud clear stereo.",
    categories: ["Audio Visual", "Gadgets"],
    price: 119.00,
    stockQuantity: 44,
    image: "https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-audio-dac-amp",
    sku: "FIIO-K5PRO-DAC",
    name: "FiiO High-Resolution Studio DAC & Amp",
    description: "Decodes 768kHz digital files with zero hiss. Powerful drive to feed high impedance 600 Ohm setups.",
    categories: ["Audio Visual"],
    price: 149.00,
    stockQuantity: 21,
    image: "https://images.unsplash.com/photo-1618384887929-16ec33fab9ef?w=400&auto=format&fit=crop&q=60"
  },

  // 3. Smart Home & IoT (28-42)
  {
    id: "prod-delux-pizza",
    sku: "ROUTER-WIFI7-PRO",
    name: "ProStream Dual-Antenna Wi-Fi 7 Router",
    description: "Equipped with advanced tri-band routing channels, lightning-fast sync metrics, multiple high-gain antenna, and enterprise-grade safety firewalls.",
    categories: ["Electronics", "Home & Office"],
    price: 189.99,
    stockQuantity: 28,
    image: "https://images.unsplash.com/photo-1625305141042-3a562ef2a99d?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-smart-bulb-rgb",
    sku: "PHILIPS-HUE-RGB",
    name: "Philips Hue Multi-Color Smart Bulb Starter Kit",
    description: "Includes hue controller bridge. Syncs ambient room lights with on-screen actions and background movie music.",
    categories: ["Smart Home", "IoT"],
    price: 99.00,
    stockQuantity: 38,
    image: "https://images.unsplash.com/photo-1558002038-1055907df827?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-smart-plug-pkg",
    sku: "TP-LINK-PLUG-4X",
    name: "Kasa Compact Smart Plug 4-Pack",
    description: "Schedule electronic power timers easily. Monitor live carbon footprints and watt usages from App dashboard.",
    categories: ["Smart Home", "IoT"],
    price: 34.99,
    stockQuantity: 95,
    image: "https://images.unsplash.com/photo-1563206767-5b18f218e8de?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-bell-door",
    sku: "RING-DOORBELL-V4",
    name: "Ring Video Doorbell FHD Security Guard",
    description: "Includes night vision infra-leds, real-time guest voice intercom, and cloud motion-sense auto snapshots.",
    categories: ["Smart Home", "IoT"],
    price: 159.00,
    stockQuantity: 25,
    image: "https://images.unsplash.com/photo-1508962914676-134849a727f0?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-smart-thermostat",
    sku: "NEST-THERM-GEN3",
    name: "Google Nest Smart Thermostat Gen 3",
    description: "Saves energy budgets automatically by analyzing household heat dissipation times. Polished metal ring interface.",
    categories: ["Smart Home", "IoT"],
    price: 219.00,
    stockQuantity: 19,
    image: "https://images.unsplash.com/photo-1610563166150-b34df4f3bcd6?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-security-cam",
    sku: "E2EE-SECURITY-CAM",
    name: "Aura 360 End-to-End Encrypted Home Camera",
    description: "Wide angle rotations, local micro-sd records, face alerts, and physical camera lens privacy shutters.",
    categories: ["Smart Home", "IoT"],
    price: 69.00,
    stockQuantity: 41,
    image: "https://images.unsplash.com/photo-1557597774-9d273605dfa9?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-co-sensor",
    sku: "NEST-PROTECT-SMK",
    name: "Google Nest Protect Smart CO & Smoke Alarm",
    description: "Speaks aloud clearly if carbon monoxide climbs. Casts immediate warning pushes to mobile endpoints.",
    categories: ["Smart Home", "IoT"],
    price: 119.00,
    stockQuantity: 29,
    image: "https://images.unsplash.com/photo-1529250830299-897e8d63e0ad?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-water-leak-sensor",
    sku: "IOT-LEAK-DETECTOR",
    name: "UltraSafe Smart Water Leak Detector Probe",
    description: "Moisture sensing node triggers immediate warning pushes if baseline damp levels rise in pipes.",
    categories: ["Smart Home", "IoT"],
    price: 24.99,
    stockQuantity: 85,
    image: "https://images.unsplash.com/photo-1504328345606-18bbc8c9d7d1?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-smart-lock-keyless",
    sku: "YALE-ASSURE-LOCK",
    name: "Yale Assure Keyless Biometric Smart Lock",
    description: "Touchpad interface with dynamic fingerprint scanning. Auto-locks instantly as you exit.",
    categories: ["Smart Home", "IoT"],
    price: 249.00,
    stockQuantity: 13,
    image: "https://images.unsplash.com/photo-1507038772120-7bef2c119452?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-curtain-motor",
    sku: "SWITCHBOT-CURTAIN-M",
    name: "SwitchBot Smart Drapery Track Motor",
    description: "Hooks onto standard curtains to automatically slide blinds open at preset sunrise alarms.",
    categories: ["Smart Home", "IoT"],
    price: 89.00,
    stockQuantity: 36,
    image: "https://images.unsplash.com/photo-1513694203232-719a280e022f?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-weather-station",
    sku: "NETATMO-WIND-STAT",
    name: "Indoor / Outdoor Wireless Meteorological Station",
    description: "Measures humidity, exact pressure barometrics, decibels, and indoor carbon dioxide levels cleanly.",
    categories: ["Smart Home", "IoT"],
    price: 169.00,
    stockQuantity: 17,
    image: "https://images.unsplash.com/photo-1530908269567-3DB56d6f9127?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-robot-vaccum",
    sku: "ROBOROCK-QRELESE",
    name: "Roborock Laser-Guided Robotic Vacuum",
    description: "Dynamic LiDAR room mapping, automatic water mop pads cleaning, and 5500Pa hyper suction motor setup.",
    categories: ["Smart Home", "IoT", "Gadgets"],
    price: 549.99,
    stockQuantity: 9,
    image: "https://images.unsplash.com/photo-1518314916301-724104255556?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-ambient-lamp",
    sku: "GOVEE-LYRA-FLOOR",
    name: "Govee Lyra RGBIC Ambient Corner Floor Lamp",
    description: "Breathtaking neon flowing lighting loops. Responsive music sync with 64 dynamic preset motifs.",
    categories: ["Smart Home", "IoT"],
    price: 129.00,
    stockQuantity: 22,
    image: "https://images.unsplash.com/photo-1507473885765-e6ed057f782c?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-smart-diffuser",
    sku: "WIFI-AROMA-DIFFUSE",
    name: "Aura Mist Wi-Fi Ultrasonic Essential Diffuser",
    description: "Adjust humidifying volume sprays via mobile schedules. Gentle color morphing mood nightlight.",
    categories: ["Smart Home", "IoT"],
    price: 49.00,
    stockQuantity: 40,
    image: "https://images.unsplash.com/photo-1608571423902-eed4a5ad8108?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-irrigation-sprinkler",
    sku: "RACHIO-3-LAWN",
    name: "Rachio 3 Lawn Water Irrigation Controller",
    description: "Automatically adjusts water schedules based on localized real weather sensor telemetry inputs.",
    categories: ["Smart Home", "IoT"],
    price: 189.00,
    stockQuantity: 12,
    image: "https://images.unsplash.com/photo-1523301343968-6a6ebf63c672?w=400&auto=format&fit=crop&q=60"
  },

  // 4. Gaming & VR (43-54)
  {
    id: "prod-ps5-pro",
    sku: "PLAYSTATION-5-PRO",
    name: "Sony PlayStation 5 Pro Console",
    description: "Advanced hardware ray-tracing, AI-enhanced super scaling, liquid metal cooling, combined with 2TB high speed SSD storage.",
    categories: ["Gaming", "Electronics"],
    price: 699.00,
    stockQuantity: 14,
    image: "https://images.unsplash.com/photo-1606813907291-d86efa9b94db?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-xbox-series-x",
    sku: "XBOX-SERIESX-1TB",
    name: "Xbox Series X Black Console (1TB)",
    description: "True 4K gaming, native DirectX ray-tracing, quick resume states, and ultimate Dolby Vision gaming engine.",
    categories: ["Gaming", "Electronics"],
    price: 499.00,
    stockQuantity: 20,
    image: "https://images.unsplash.com/photo-1605901309584-818e25960a8f?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-switch-oled",
    sku: "NINTENDO-SWITCH-OLED",
    name: "Nintendo Switch (OLED Screen, Neon Blue/Red)",
    description: "Vibrant 7-inch OLED panel. Wide adjustable kickstand, wired LAN port dock, and 64GB in-built flash storage.",
    categories: ["Gaming", "Electronics"],
    price: 349.00,
    stockQuantity: 30,
    image: "https://images.unsplash.com/photo-1578301978693-85fa9c0320b9?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-oculus-quest-4",
    sku: "META-QUEST4-256G",
    name: "Meta Quest 4 Mixed-Reality Headset",
    description: "Pancake optics, high density 4K resolution per eye, passthrough full color cameras, and integrated spatial sound.",
    categories: ["Gaming", "Electronics", "Gadgets"],
    price: 499.00,
    stockQuantity: 16,
    image: "https://images.unsplash.com/photo-1612287230202-1bf1d85d1bdf?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-rog-ally-pro",
    sku: "ASUS-ROGALLY-Z1E",
    name: "Asus ROG Ally Pro Gaming Handheld",
    description: "Powered by AMD Ryzen Z1 Extreme. Full desktop Windows OS console, 120Hz display, and silent fluid cooling.",
    categories: ["Gaming", "Electronics"],
    price: 599.00,
    stockQuantity: 18,
    image: "https://images.unsplash.com/photo-1578301978693-85fa9c0320b9?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-dualsense-edge",
    sku: "SONY-DUALSENSE-EDGE",
    name: "DualSense Edge Modular Pro Controller",
    description: "Replaceable stick modules, mapped back paddle buttons, stick sensitivity profile graphs, and hair triggers blocks.",
    categories: ["Gaming"],
    price: 199.00,
    stockQuantity: 25,
    image: "https://images.unsplash.com/photo-1606144042614-b2417e99c4e3?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-xbox-elite-v2",
    sku: "XBOX-ELITE-RESERVE",
    name: "Xbox Elite Series 2 Pro Controller",
    description: "Interchangeable thumbsticks, rubberized grip coating, up to 40 hours wireless charges, and carrying storage dock case.",
    categories: ["Gaming"],
    price: 179.99,
    stockQuantity: 22,
    image: "https://images.unsplash.com/photo-1602810318383-e386cc2a3ccf?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-headset-astro",
    sku: "ASTRO-A50-WIRELESS",
    name: "Astro A50 Spatial Gaming Headset v2",
    description: "Lag-free 2.4Ghz wireless audio. Dynamic Dolby Audio, built-in EQ curves, and heavy base station charging stand.",
    categories: ["Gaming", "Audio Visual"],
    price: 299.00,
    stockQuantity: 15,
    image: "https://images.unsplash.com/photo-1599669454699-248893623440?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-steering-wheel",
    sku: "LOGITECH-G923-WHEEL",
    name: "Logitech G923 TrueForce Racing Wheel",
    description: "Fidelity feedback system, premium leather rim, brushed metal pedals, and customized RPM lights indicator.",
    categories: ["Gaming"],
    price: 399.00,
    stockQuantity: 10,
    image: "https://images.unsplash.com/photo-1563720223185-11003d516935?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-capture-card",
    sku: "ELGATO-HD60X-CAP",
    name: "Elgato HD60 X Pro USB-C Capture Card",
    description: "Stream raw 4K60 HDR games with zero latency. VRR passthrough and direct OBS integration.",
    categories: ["Gaming", "Audio Visual"],
    price: 179.00,
    stockQuantity: 30,
    image: "https://images.unsplash.com/photo-1468495244123-6c6c332eeece?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-game-ssd-4tb",
    sku: "SAMSUNG-990PRO-4TB",
    name: "Samsung 990 PRO NVMe SSD v2 (4TB)",
    description: "Sustained speeds up to 7450 MB/s. Built-in aluminum cooling heatsink module, fitting PS5 directly.",
    categories: ["Gaming", "Electronics"],
    price: 329.00,
    stockQuantity: 40,
    image: "https://images.unsplash.com/photo-1593305841991-05c297ba4575?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-pc-casergb",
    sku: "LIANLI-O11-DYNAMIC",
    name: "Lian Li O11 Dynamic Tempered Glass Tower",
    description: "Ultimate dual chamber chassis. Premium glass panels, extensive radiator placements, and gorgeous RGB ventilation frames.",
    categories: ["Gaming", "Home & Office"],
    price: 149.00,
    stockQuantity: 12,
    image: "https://images.unsplash.com/photo-1587202372775-e229f172b9d7?w=400&auto=format&fit=crop&q=60"
  },

  // 5. Monitors & Displays (55-66)
  {
    id: "prod-smart-led-tv",
    sku: "OLED-SMART-TV-55",
    name: "Precision OLED Smart Cinema TV (55\")",
    description: "Cinematic depth, true pitch blacks, fluid display rates, and intelligent acoustics processing.",
    categories: ["Home & Office", "Display"],
    price: 649.00,
    stockQuantity: 18,
    image: "https://images.unsplash.com/photo-1593305841991-05c297ba4575?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-monitor-curved-49",
    sku: "ODYSSEY-G9-49",
    name: "Odyssey G9 49\" Curved Super UltraWide",
    description: "Dual Quad HD 240Hz screen. Immense 1000R curvature matched with core sync backlights lighting engine.",
    categories: ["Home & Office", "Display"],
    price: 1199.00,
    stockQuantity: 10,
    image: "https://images.unsplash.com/photo-1527443154391-507e9dc6c5cc?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-monitor-creators",
    sku: "LG-PRO-CREATIVE-32",
    name: "LG UltraFine IPS 32\" 4K HDR Monitor",
    description: "True sRGB 99% color profile calibrations. Sleek height-adjustable clamp arm stand configuration.",
    categories: ["Home & Office", "Display"],
    price: 599.00,
    stockQuantity: 15,
    image: "https://images.unsplash.com/photo-1585776245991-cf89dd7fc73a?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-portable-display",
    sku: "PORTABLE-IPS-15",
    name: "PixelView Portable 15.6\" FHD IPS Screen",
    description: "Lightweight external mobile display. Single cable USB-C power delivery, folding folio stand cover included.",
    categories: ["Home & Office", "Display"],
    price: 159.00,
    stockQuantity: 35,
    image: "https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-hd-projector",
    sku: "XGIMI-HALO-PROJ",
    name: "Nebula Cinema HD Auto-Focus Projector",
    description: "Throws crisp 120-inch 1080P screen images anywhere. Fully integrated Android TV and internal Harman Kardon stereo.",
    categories: ["Audio Visual", "Display"],
    price: 499.00,
    stockQuantity: 14,
    image: "https://images.unsplash.com/photo-1535016120720-40c646be5580?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-pico-projector",
    sku: "PICO-LUMI-MINI",
    name: "LumiPocket Mini Battery Handheld Projector",
    description: "Extremely compact pocketable projector. Perfect for backyard camping tent displays and quick office slideshows.",
    categories: ["Display", "Gadgets"],
    price: 149.00,
    stockQuantity: 28,
    image: "https://images.unsplash.com/photo-1535016120720-40c646be5580?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-monitor-gamer-27",
    sku: "ROG-SWIFT-27-2K",
    name: "Asus ROG Swift 27\" Fast-IPS Gaming Monitor",
    description: "Smooth 1ms 240Hz refresh rates. G-SYNC compatible, certified HDR400, custom gaming ergonomics base stand.",
    categories: ["Home & Office", "Display", "Gaming"],
    price: 379.00,
    stockQuantity: 20,
    image: "https://images.unsplash.com/photo-1542751371-adc38448a05e?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-monitor-creators-eink",
    sku: "DASUNG-EINK-13",
    name: "Dasung e-Ink 13.3\" Paperless USB Monitor",
    description: "Unparalleled eye-safety comfort. True paper-like panel with zero blue emissions, preventing major optic exhausts.",
    categories: ["Home & Office", "Display"],
    price: 399.00,
    stockQuantity: 8,
    image: "https://images.unsplash.com/photo-1515378791036-0648a3ef77b2?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-monitor-stand-dual",
    sku: "DUAL-ALU-DESKARMS",
    name: "Titan Dual Heavy-Duty Gas Spring Monitor Arms",
    description: "Clears massive desk real estate. Holds individual heavy panels up to 34 inches with exact gas strut balances.",
    categories: ["Home & Office"],
    price: 89.00,
    stockQuantity: 55,
    image: "https://images.unsplash.com/photo-1618519764620-7403abdbfee9?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-rgb-screenbar",
    sku: "BENQ-SCREENBAR-HALO",
    name: "BenQ Screenbar Halo Monitor Light Bar",
    description: "Clamps onto monitor crown to shine workspace without screen glares. Intelligent ambient backlight, control puck.",
    categories: ["Home & Office", "Smart Home"],
    price: 129.00,
    stockQuantity: 44,
    image: "https://images.unsplash.com/photo-1518455027359-f3f8164ba6bd?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-monitor-deskmat",
    sku: "FELT-DESKMAT-LARGE",
    name: "Merino Wool Large Felt Desk Padding",
    description: "Double layered felt structure. Heavy anti-skid rubber bottom ensures fine cursor tracking and warm wrist rests.",
    categories: ["Home & Office"],
    price: 34.99,
    stockQuantity: 110,
    image: "https://images.unsplash.com/photo-1600003014755-ba31aa59c4b6?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-glass-riser",
    sku: "MONITOR-GLASS-RISER",
    name: "Chamber Tempered Glass Monitor Riser Pod",
    description: "Solid clear glass riser with brushed steel tubes. Houses keyboard nested underneath beautifully.",
    categories: ["Home & Office"],
    price: 29.99,
    stockQuantity: 70,
    image: "https://images.unsplash.com/photo-1595206133361-b1fe343e5e23?w=400&auto=format&fit=crop&q=60"
  },

  // 6. Keyboards & Desk Accessories (67-78)
  {
    id: "prod-ergo-chair",
    sku: "OFFICE-ERGO-CHAIR",
    name: "Ergonomic Lumbar-Support Task Chair",
    description: "Premium mesh weaving responsive spine tracking, adaptive arm rests, and steel frame weight structure.",
    categories: ["Home & Office", "Furniture"],
    price: 199.00,
    stockQuantity: 15,
    image: "https://images.unsplash.com/photo-1505691938895-1758d7feb511?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-keyboard-rgb",
    sku: "KEYBOARD-MX-MECH",
    name: "MX Master CNC Mechanical Keyboard",
    description: "Premium aircraft-grade solid aluminum chassis, tactile brown switches, bright custom white backlight, and typing comfort.",
    categories: ["Home & Office", "Accessories"],
    price: 149.00,
    stockQuantity: 25,
    image: "https://images.unsplash.com/photo-1618384887929-16ec33fab9ef?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-desk-ledbar",
    sku: "LED-LIGHTBAR-DESK",
    name: "Minimalist Ambient Desk Monitor Lamp",
    description: "Adjustable color temperature clamps directly to monitor crowns, preventing screens reflections.",
    categories: ["Home & Office", "Accessories"],
    price: 49.00,
    stockQuantity: 74,
    image: "https://images.unsplash.com/photo-1518455027359-f3f8164ba6bd?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-ergo-mouse-pro",
    sku: "MS-MX-MASTER-3S",
    name: "MX Master 3S Ergonomic Precision Mouse",
    description: "Ultra-quiet electromagnetic MagSpeed scroll wheel. 8K DPI sensor tracks perfectly on glass panes.",
    categories: ["Home & Office", "Accessories"],
    price: 99.00,
    stockQuantity: 62,
    image: "https://images.unsplash.com/photo-1615663245857-ac93bb7c39e7?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-mac-keypad",
    sku: "APPLE-MAGIC-KEYPAD",
    name: "Apple Magic Keyboard with Touch ID",
    description: "Vibrant silver-white keys. Fast biometric login matching Apple hardware chips perfectly.",
    categories: ["Home & Office", "Computing"],
    price: 149.00,
    stockQuantity: 18,
    image: "https://images.unsplash.com/photo-1560769629-975ec94e6a86?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-trackpad-external",
    sku: "APPLE-MAGIC-TRACKPAD",
    name: "Magic Touchpad (Stardust Silver)",
    description: "Beautiful seamless glass profile supporting full Multi-Touch gestures and haptic pressure mechanisms.",
    categories: ["Home & Office", "Computing"],
    price: 129.00,
    stockQuantity: 24,
    image: "https://images.unsplash.com/photo-1541140111813-8222e9d90981?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-keychron-k2",
    sku: "KEYCHRON-K2-BLUE",
    name: "Keychron K2 Bluetooth Mechanical Setup",
    description: "75% compact lay. Double shot pbt keycaps, hot-swappable red switches, double OS compatible layouts.",
    categories: ["Gaming", "Computing"],
    price: 89.00,
    stockQuantity: 41,
    image: "https://images.unsplash.com/photo-1618384887929-16ec33fab9ef?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-mousepad-desk",
    sku: "FELT-LEATHER-PAD",
    name: "Artisan Leather Edge Felt Blotter Pad",
    description: "Rich cowhide leather accents framing tightly woven wool. Elevates workspaces aesthetic structure instantly.",
    categories: ["Home & Office"],
    price: 45.00,
    stockQuantity: 85,
    image: "https://images.unsplash.com/photo-1631009185095-e763f2951435?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-vertical-dock",
    sku: "ALU-LAPTOP-STANDV",
    name: "Vertical Dual Gravity Laptop Dock",
    description: "Docks notebooks vertically to free screen space. Auto weight adjusting grips made of solid space grade aluminum.",
    categories: ["Home & Office", "Computing"],
    price: 39.00,
    stockQuantity: 58,
    image: "https://images.unsplash.com/photo-1588872657578-7efd1f1555ed?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-headphone-holder",
    sku: "DESK-CLAMP-HOLDER",
    name: "Desk Clamp Aluminum Headphone Hanger",
    description: "Clamps onto desks easily with non-scratch rubber cushions. Holds dual massive cans securely with base routing pegs.",
    categories: ["Home & Office", "Audio Visual"],
    price: 19.99,
    stockQuantity: 120,
    image: "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-cable-holder-magnetic",
    sku: "MAG-CABLE-BLOCKS",
    name: "Aura Magnetic Heavy Cable Pod Rails",
    description: "Prevents cord slippages. Keeps lightning, type-c, and power rails organized at desk borders.",
    categories: ["Home & Office"],
    price: 24.99,
    stockQuantity: 130,
    image: "https://images.unsplash.com/photo-1522204523234-8729aa6e3d5f?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-wooden-organiser",
    sku: "VALET-TRAY-OAK",
    name: "Solid Oak Valet Tray & Phone Pen Stand",
    description: "Locally hand-polished timber valet tray. Perfect catch-all for keys, smartwatches, and stylus devices.",
    categories: ["Home & Office"],
    price: 49.00,
    stockQuantity: 30,
    image: "https://images.unsplash.com/photo-1532372320978-9b4d8a3a0245?w=400&auto=format&fit=crop&q=60"
  },

  // 7. Chargers, Power & Cables (79-90)
  {
    id: "prod-charger-gan-100",
    sku: "GAN-100W-TRAVEL",
    name: "HyperCharge 100W GaN Travel Adapter",
    description: "Gallium Nitride charging technology. 3x USB-C and 1x USB-A ports power laptops and phones in a tiny brick shell.",
    categories: ["Computing", "Accessories"],
    price: 59.99,
    stockQuantity: 140,
    image: "https://images.unsplash.com/photo-1583863788434-e58a36330cf0?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-mag-battery-pack",
    sku: "ANKER-MAGGO-10K",
    name: "Anker MagSafe Active PowerBank (10000mAh)",
    description: "Clings magnetically onto smart devices while discharging. Flip-out metal stand, clean LCD battery diagnostics.",
    categories: ["Mobile", "Accessories"],
    price: 49.00,
    stockQuantity: 88,
    image: "https://images.unsplash.com/photo-1622445262465-24819af52287?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-powerbank-heavy",
    sku: "POWER-BANK-25K",
    name: "Titan Charge Heavy-Duty Laptop Charger (25000mAh)",
    description: "Extremely heavy high-density cell structures. Outputs dual 100W paths to power laptop batteries synchronously.",
    categories: ["Computing", "Accessories"],
    price: 119.00,
    stockQuantity: 42,
    image: "https://images.unsplash.com/photo-1585338111222-d402e1640985?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-desk-power-strip",
    sku: "BASEUS-DESK-65WStrip",
    name: "HexaGlow Desk Power Hub (65W Native GaN)",
    description: "Features 3 AC modular sockets and 4 fast USB ports built-in. Sits neatly next to computer monitors.",
    categories: ["Home & Office", "Accessories"],
    price: 45.00,
    stockQuantity: 64,
    image: "https://images.unsplash.com/photo-1563206767-5b18f218e8de?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-magsafe-charging-stand",
    sku: "AURA-3IN1-MAGSTAND",
    name: "Aura 3-in-1 Triple Device MagSafe Stand",
    description: "Suspends iPhone, Apple Watch, and Airpods case floating gracefully. Solid weighted base prevents tipping.",
    categories: ["Mobile", "Accessories"],
    price: 89.00,
    stockQuantity: 46,
    image: "https://images.unsplash.com/photo-1622445262465-24819af52287?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-car-magsafe-charger",
    sku: "AUTO-CHARGE-AIR",
    name: "VentGrip active Car Wireless Charger",
    description: "Locks onto air conditoners vents firmly. Up to 15W induction power, auto locking jaws hold devices securely.",
    categories: ["Mobile", "Accessories"],
    price: 34.00,
    stockQuantity: 72,
    image: "https://images.unsplash.com/photo-1586105251261-72a756497a11?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-travel-case",
    sku: "CORD-ORGANIZER-BAG",
    name: "EVA Hard Shell Power Cable Organizer Travel Case",
    description: "Velcro inner pockets wrap cables neatly. Hard shockproof shield guards adapters against water splash or crush.",
    categories: ["Computing", "Accessories"],
    price: 24.99,
    stockQuantity: 110,
    image: "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-lightning-braided",
    sku: "BRAIDED-LIGHT-3X",
    name: "Anchor Braided Kevlar Lightning Cable (2m)",
    description: "Stitched with high-strength military grade bulletproof fibers. Supports 30W speed and extreme bending fatigue tests.",
    categories: ["Mobile", "Accessories"],
    price: 18.00,
    stockQuantity: 180,
    image: "https://images.unsplash.com/photo-1611532736597-de2d4265fba3?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-typec-display-cable",
    sku: "TYPEC-VIDEO-USB4",
    name: "True USB4 40Gbps Video Power Cable",
    description: "Transmits crisp 8K60 video feeds while feeding 240W power. Rugged gold-plated aluminum connector crowns.",
    categories: ["Computing", "Accessories"],
    price: 28.00,
    stockQuantity: 140,
    image: "https://images.unsplash.com/photo-1541140111813-8222e9d90981?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-hdmi-fibra",
    sku: "HDMI-FIBRE-8K",
    name: "Active Optic Fiber Real HDMI 2.1 Cable (10m)",
    description: "Supports uncompressed 48Gbps feeds over immense distance lengths without signal droops. Ideal for smart home projectors.",
    categories: ["Audio Visual", "Display"],
    price: 59.00,
    stockQuantity: 35,
    image: "https://images.unsplash.com/photo-1535016120720-40c646be5580?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-ssd-enclosure",
    sku: "NVME-USB4-CLAMP",
    name: "USB4 Dual Bay NVMe SSD Enclosure Tool",
    description: "Tool-free slide locking mechanism. Thick aluminum rib grooves keep heat down, boosting readups to 40Gbps.",
    categories: ["Computing"],
    price: 69.00,
    stockQuantity: 52,
    image: "https://images.unsplash.com/photo-1593305841991-05c297ba4575?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-ups-battery-backup",
    sku: "APC-UPS-900W",
    name: "APC Back-UPS Sine-wave Power Guard",
    description: "Protects sensitive server computers from power surges. Battery backups trigger synchronously in 4ms, preventing data loss.",
    categories: ["Computing", "Home & Office"],
    price: 199.00,
    stockQuantity: 15,
    image: "https://images.unsplash.com/photo-1518770660439-4636190af475?w=400&auto=format&fit=crop&q=60"
  },

  // 8. Wearables & Health Monitors (91-100)
  {
    id: "prod-gourmet-burger",
    sku: "WATCH-GPS-TITAN",
    name: "UltraSmart GPS Sports Fitness Watch",
    description: "Rugged design with continuous blood oxygen monitoring, multi-sport tracking metrics, precise offline maps, and titanium casing structure.",
    categories: ["Electronics", "Gadgets"],
    price: 299.00,
    stockQuantity: 40,
    image: "https://images.unsplash.com/photo-1508685096489-7aacd43bd3b1?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-ring-oura",
    sku: "OURA-RING-O4",
    name: "Helios Biometric Smart Health Ring",
    description: "Measures continuous skin temp fluctuations, oxygen metrics, sleep efficiency patterns in a sleek lightweight grade titanium band.",
    categories: ["Wearables", "Gadgets"],
    price: 299.00,
    stockQuantity: 28,
    image: "https://images.unsplash.com/photo-1599643478518-a784e5dc4c8f?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-band-fitness",
    sku: "FITBIT-CHARGE-7",
    name: "Fitbit Charge 7 Slim Tracker",
    description: "Sleek low profile bracelet. GPS tracking, integrated ECG sensors, sleep health reports, paired with 7-day battery cells.",
    categories: ["Wearables"],
    price: 149.00,
    stockQuantity: 50,
    image: "https://images.unsplash.com/photo-1575311373937-040b8e1fd5b6?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-scale-smart",
    sku: "BODY-BIO-SCALE",
    name: "Aura Smart Bio-Impedance Body Scale",
    description: "Vibrant screen monitors heart rate, visceral fat mass, muscle density percentages. Uploads logs straight to App.",
    categories: ["Wearables", "Smart Home"],
    price: 79.99,
    stockQuantity: 34,
    image: "https://images.unsplash.com/photo-1574269909862-7e1d70bb8078?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-watch-band-sport",
    sku: "SILICONE-SPORT-LOOP",
    name: "Breathable Silicone Sport Loop Band",
    description: "Perforated design improves air ventilation. Highly dynamic stretch elastic bounds snugly during sports workouts.",
    categories: ["Wearables", "Accessories"],
    price: 24.00,
    stockQuantity: 120,
    image: "https://images.unsplash.com/photo-1542496658-e33a6d0d50f6?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-gluco-monitor",
    sku: "BLOOD-GLUCOSE-CGM",
    name: "UltraSafe Continuous Smart Glucose Sensor",
    description: "Pain-free tiny skin needle sends continuous glucose charts directly to smartphones, keeping users informed safely.",
    categories: ["Wearables"],
    price: 199.00,
    stockQuantity: 30,
    image: "https://images.unsplash.com/photo-1516281731441-df14736fbd8c?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-sleep-band",
    sku: "DREAM-BRAIN-SLEEP",
    name: "Somnia EEG Brainwave Sleep headband",
    description: "Measures precise sleep cortex states. Emures subtle acoustic soundscapes to deepen deep sleep patterns safely.",
    categories: ["Wearables"],
    price: 349.00,
    stockQuantity: 12,
    image: "https://images.unsplash.com/photo-1518241353330-0f7941c2d9b5?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-bp-cuff",
    sku: "BP-CUFF-SMART-OS",
    name: "Withings Wi-Fi Oscillometric Blood Pressure Arm Cuff",
    description: "One-touch inflation cuff. Generates immediate cardio graphs and syncs logs to secure health databases.",
    categories: ["Wearables"],
    price: 119.00,
    stockQuantity: 24,
    image: "https://images.unsplash.com/photo-1603398938378-e54ebb446fd4?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-air-purifier-strap",
    sku: "DYSON-AIR-MASK",
    name: "Urban Shield Portable Active HEPA Facemask",
    description: "Compact battery purifier sweeps away 99% micro particles, delivering double filtered fresh oxygen inside busy subways.",
    categories: ["Wearables", "Gadgets"],
    price: 229.00,
    stockQuantity: 15,
    image: "https://images.unsplash.com/photo-1551488831-00ddcb6c6bd3?w=400&auto=format&fit=crop&q=60"
  },
  {
    id: "prod-hearing-aid",
    sku: "DSP-SMART-HEAR",
    name: "DirectDSP Programmable Smart Hearing Amplifiers",
    description: "Discreet design with digital sound frequency shaping channels, noise reduction blocks, and charging carrying dock casing.",
    categories: ["Wearables", "Audio Visual"],
    price: 399.00,
    stockQuantity: 11,
    image: "https://images.unsplash.com/photo-1590658268037-6bf12165a8df?w=400&auto=format&fit=crop&q=60"
  }
];

export const LOCAL_SEED_PRODUCTS: StoreProduct[] = RAW_SEED_PRODUCTS.map(item => ({
  ...item,
  price: Math.round(item.price * 100)
}));
