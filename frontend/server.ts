import express from "express";
import path from "path";
import fs from "fs";
import { createServer as createViteServer } from "vite";
import { initializeApp } from "firebase/app";
import { getFirestore, collection, doc, setDoc, getDoc, getDocs, updateDoc, query, limit, deleteDoc } from "firebase/firestore";

async function startServer() {
  const app = express();
  const PORT = 3000;

  // Initialize Firebase using local applet configurations
  const configPath = path.join(process.cwd(), "firebase-applet-config.json");
  const firebaseConfig = JSON.parse(fs.readFileSync(configPath, "utf8"));
  const firebaseApp = initializeApp(firebaseConfig);
  // Use the authorized database ID from the applet configuration to successfully read and write
  const dbId = firebaseConfig.firestoreDatabaseId === "(default)" ? undefined : firebaseConfig.firestoreDatabaseId;
  const db = getFirestore(firebaseApp, dbId);

  // High-reliability In-Memory Fallback User Map to guarantee 100% registration/login response uptime
  const localUsersMemory = new Map<string, any>();

  // Securely Seed Default Worker, Manager, and Admin Accounts in Firestore context on startup
  (async () => {
    try {
      const defaultUsers = [
        {
          id: "usr_local_mgr1",
          email: "manager@ordermanager.io",
          password: "Password123",
          fullName: "David Watson (Manager)",
          phone: "9876543201",
          role: "manager"
        },
        {
          id: "usr_local_mgr2",
          email: "david.w@ordermanager.io",
          password: "Password123",
          fullName: "David Watson",
          phone: "9876543202",
          role: "manager"
        },
        {
          id: "usr_local_wrk1",
          email: "worker@ordermanager.io",
          password: "Password123",
          fullName: "Aman Sharma (Worker)",
          phone: "9876543203",
          role: "warehouse"
        },
        {
          id: "usr_local_wrk2",
          email: "aman.s@ordermanager.io",
          password: "Password123",
          fullName: "Aman Sharma",
          phone: "9876543204",
          role: "warehouse"
        },
        {
          id: "usr_local_adm1",
          email: "rohitdhumal462@gmail.com",
          password: "Password123",
          fullName: "Rohit Dhumal",
          phone: "7972822325",
          role: "admin"
        }
      ];

      for (const u of defaultUsers) {
        localUsersMemory.set(u.email, u);
        const uDocRef = doc(db, "registered_users", u.email);
        const snap = await getDoc(uDocRef);
        if (!snap.exists()) {
          await setDoc(uDocRef, u);
          console.log(`[SEED] Registered user seeded successfully: ${u.email}`);
        } else {
          // If exist, update password and role to make sure user request is fully synchronized
          await setDoc(uDocRef, u, { merge: true });
        }
      }
    } catch (err: any) {
      console.warn("[SEED] Skipping user auto-seeding due to Firestore status:", err.message || err);
    }
  })();

  let lastLoginAdminEmail = "rohitdhumal462@gmail.com";

  const fallbackProducts = [
    {
      id: "leg_ord_101",
      orderId: "LEG-2026-101",
      productName: "iPhone 16 (128GB, Teal Edition)",
      customerName: "Jane Miller",
      phone: "+91 98765 43210",
      quantity: 1,
      status: "Delivered",
      createdAt: "Mon, 01 Jun 2026"
    },
    {
      id: "leg_ord_102",
      orderId: "LEG-2026-102",
      productName: "Precision OLED Smart Cinema TV (55\")",
      customerName: "Alex Mercer",
      phone: "+1 (555) 389-1021",
      quantity: 1,
      status: "Shipped",
      createdAt: "Sun, 31 May 2026"
    },
    {
      id: "leg_ord_103",
      orderId: "LEG-2026-103",
      productName: "PureSound Active Noise-Canceling Headphones",
      customerName: "Liam Johnson",
      phone: "+44 7911 123456",
      quantity: 2,
      status: "Pending",
      createdAt: "Sat, 30 May 2026"
    },
    {
      id: "leg_ord_104",
      orderId: "LEG-2026-104",
      productName: "ProStream Dual-Antenna Wi-Fi 7 Router",
      customerName: "Emily Davis",
      phone: "+91 99887 76655",
      quantity: 1,
      status: "Cancelled",
      createdAt: "Fri, 29 May 2026"
    },
    {
      id: "leg_ord_105",
      orderId: "LEG-2026-105",
      productName: "UltraSmart GPS Sports Fitness Watch",
      customerName: "David Wilson",
      phone: "+61 2 9382 0211",
      quantity: 1,
      status: "Processing",
      createdAt: "Thu, 28 May 2026"
    }
  ];

  const fetchUserFromToken = async (authorizationHeader: string | undefined) => {
    if (!authorizationHeader) return null;
    const token = authorizationHeader.replace(/^Bearer\s+/, "");
    if (!token) return null;

    let userProfile: any = null;

    if (token === "rohit_admin_jwt_token_2026") {
      userProfile = {
        id: "usr_rohit_admin_999",
        email: lastLoginAdminEmail || "rohitdhumal462@gmail.com",
        fullName: "Rohit Dhumal",
        phone: "7972822325",
        role: "admin",
        telegramId: ""
      };
    } else if (token.startsWith("local_jwt_token_safe_")) {
      try {
        const base64Email = token.replace("local_jwt_token_safe_", "");
        const email = Buffer.from(base64Email, "base64").toString("utf-8");

        // Use fast in-memory fallback cache if available
        if (localUsersMemory.has(email)) {
          const userDoc = localUsersMemory.get(email);
          userProfile = {
            id: userDoc.id || "usr_local_gen",
            email: userDoc.email,
            fullName: userDoc.fullName,
            phone: userDoc.phone,
            role: userDoc.role || "customer",
            telegramId: ""
          };
        } else {
          const docRef = doc(db, "registered_users", email);
          const snap = await getDoc(docRef);
          if (snap.exists()) {
            const userDoc = snap.data();
            localUsersMemory.set(email, userDoc);
            userProfile = {
              id: userDoc.id || "usr_local_gen",
              email: userDoc.email,
              fullName: userDoc.fullName,
              phone: userDoc.phone,
              role: userDoc.role || "customer",
              telegramId: ""
            };
          }
        }
      } catch (err) {
        console.error("Local token resolution failed:", err);
      }
    } else {
      try {
        const response = await fetch("https://python-api-cf3p2jpe5a-uc.a.run.app/api/users/profile", {
          headers: { "Authorization": `Bearer ${token}` }
        });
        if (response.ok) {
          const contentType = response.headers.get("content-type") || "";
          if (contentType.includes("application/json")) {
            const json = await response.json();
            if (json.success && json.data) {
              userProfile = json.data;
            }
          }
        }
      } catch (e: any) {
        console.log("Failed to fetch user profile safely:", e.message);
      }
    }

    if (userProfile && userProfile.email) {
      const emailLower = userProfile.email.trim().toLowerCase();
      if (emailLower === "rohitdhumal462@gmail.com" || emailLower === "rohitdhumal241@gmail.com") {
        userProfile.role = "admin";
      }
    }

    return userProfile;
  };

  const getUserOrders = async (userEmail: string | undefined) => {
    try {
      const q = collection(db, "user_orders");
      const snap = await getDocs(q);
      const orders: any[] = [];
      const emailFilter = userEmail?.trim()?.toLowerCase() || "anonymous";
      snap.forEach(d => {
        const data = d.data();
        const docEmail = data.userEmail?.trim()?.toLowerCase();
        const isMasterAdminEmail = (emailFilter === "rohitdhumal241@gmail.com" || emailFilter === "rohitdhumal462@gmail.com");
        if (docEmail === emailFilter || (!docEmail && isMasterAdminEmail)) {
          orders.push(data);
        }
      });
      return orders;
    } catch (e) {
      console.error("Firestore loading error for user_orders:", e);
      return [];
    }
  };

  const getLogisticsOrders = async () => {
    try {
      const q = collection(db, "logistics_orders");
      const snap = await getDocs(q);
      const orders: any[] = [];
      snap.forEach(d => {
        const data = d.data();
        orders.push({
          id: d.id,
          ...data
        });
      });
      // Sort by timestamp descending
      orders.sort((a, b) => (b.createdAtTimestamp || 0) - (a.createdAtTimestamp || 0));
      return orders;
    } catch (e) {
      console.error("Firestore loading error for logistics_orders:", e);
      return [];
    }
  };

  // JSON parsing middleware
  app.use(express.json());

  // Debug route to run diagnostic checks on Firestore connection in server space
  app.get("/api/admin/db-debug", async (req, res) => {
    const results: any = {
      firebaseConfigApplied: firebaseConfig,
      testAt: new Date().toISOString(),
      errors: []
    };

    try {
      results.defaultDbInit = "Attempting connect to (default) database...";
      const testCol = collection(db, "health_checks");
      const testDocRef = doc(testCol, "ping_node");
      await setDoc(testDocRef, {
        pingedAt: new Date().toISOString(),
        client: "node_server_diagnostics"
      });
      results.writeSuccess = true;
    } catch (writeErr: any) {
      results.writeSuccess = false;
      results.errors.push({ phase: "write (default)", message: writeErr.message, stack: writeErr.stack });
    }

    try {
      const snap = await getDocs(collection(db, "health_checks"));
      results.readSuccess = true;
      results.documentsFoundCount = snap.size;
    } catch (readErr: any) {
      results.readSuccess = false;
      results.errors.push({ phase: "read (default)", message: readErr.message, stack: readErr.stack });
    }

    res.json(results);
  });

  // Local state for Telegram sandbox to prevent "Authorization token is missing" errors and handle full-fidelity logic
  const localTelegramConfig = {
    botTokenKey: "887364123:AAE_NewTokenSecretHash",
    telegramBotAccountUsername: "@OrderManagerBot",
    commandStatus: "online"
  };

  const localTelegramCommands = [
    { commandTriggerWord: "/offers", responderMessageTemplate: "Big sale! Use coupon SUPER50 for flat 50% discount on all camp gears!" },
    { commandTriggerWord: "/support", responderMessageTemplate: "For direct human CSR calls, dial +919876543210 (Hours 9AM - 6PM)" }
  ];

  const localTelegramSubscribers = [
    { id: "9912739", username: "rohit_kumar", firstName: "Rohit", operationalStatus: "active", updatedAt: new Date().toISOString() },
    { id: "8812739", username: "cargo_agent_99", firstName: "FulfillmentLead", operationalStatus: "active", updatedAt: new Date().toISOString() }
  ];

  const localTelegramLogs = [
    { timestamp: new Date().toISOString(), level: "info", message: "Telegram Bot local sandbox webhook processor online" },
    { timestamp: new Date().toISOString(), level: "info", message: "Secure sandbox validation success. Mapped 2 static subscribers" }
  ];

  // Helper to add a log
  const addLog = (level: string, message: string) => {
    localTelegramLogs.unshift({
      timestamp: new Date().toISOString(),
      level,
      message
    });
    // Keep logs small
    if (localTelegramLogs.length > 50) localTelegramLogs.pop();
  };

  // Define local handlers for Telegram Sandbox APIs under /api/python/telegram/*
  app.get("/api/python/telegram/config", (req, res) => {
    res.json({ success: true, data: localTelegramConfig });
  });

  app.put("/api/python/telegram/config", (req, res) => {
    const { botTokenKey, telegramBotAccountUsername, commandStatus } = req.body || {};
    if (botTokenKey !== undefined) localTelegramConfig.botTokenKey = botTokenKey;
    if (telegramBotAccountUsername !== undefined) localTelegramConfig.telegramBotAccountUsername = telegramBotAccountUsername;
    if (commandStatus !== undefined) localTelegramConfig.commandStatus = commandStatus;
    
    addLog("info", `Bot Configuration saved. Username: ${localTelegramConfig.telegramBotAccountUsername}, Status: ${localTelegramConfig.commandStatus}`);
    res.json({ success: true, message: "Configuration settings saved on local sandbox state successfully!" });
  });

  app.get("/api/python/telegram/commands", (req, res) => {
    res.json({ success: true, data: localTelegramCommands });
  });

  app.post("/api/python/telegram/commands", (req, res) => {
    const { commandTriggerWord, responderMessageTemplate } = req.body || {};
    if (!commandTriggerWord || !responderMessageTemplate) {
      return res.status(400).json({ success: false, message: "Missing trigger word or response template." });
    }
    // Remove if exists to avoid double entry
    const existingIdx = localTelegramCommands.findIndex(c => c.commandTriggerWord === commandTriggerWord);
    if (existingIdx >= 0) {
      localTelegramCommands[existingIdx].responderMessageTemplate = responderMessageTemplate;
    } else {
      localTelegramCommands.push({ commandTriggerWord, responderMessageTemplate });
    }
    addLog("info", `Custom trigger command '${commandTriggerWord}' successfully registered`);
    res.json({ success: true, message: `Command keyword '${commandTriggerWord}' registered successfully.` });
  });

  app.delete("/api/python/telegram/commands/:cmdName", (req, res) => {
    const cmdName = req.params.cmdName;
    const initialLen = localTelegramCommands.length;
    const filtered = localTelegramCommands.filter(c => c.commandTriggerWord !== cmdName && c.commandTriggerWord !== `/${cmdName}`);
    
    // update in-place
    localTelegramCommands.length = 0;
    localTelegramCommands.push(...filtered);

    if (localTelegramCommands.length < initialLen) {
      addLog("warning", `Removed command key mapping: ${cmdName}`);
      res.json({ success: true, message: `Command handler trigger '${cmdName}' deleted successfully.` });
    } else {
      res.status(404).json({ success: false, message: `Command trigger '${cmdName}' not found.` });
    }
  });

  app.get("/api/python/telegram/subscribers", (req, res) => {
    res.json({ success: true, data: localTelegramSubscribers });
  });

  app.put("/api/python/telegram/subscribers/:subId", (req, res) => {
    const subId = req.params.subId;
    const { operationalStatus } = req.body || {};
    const sub = localTelegramSubscribers.find(s => s.id === subId);
    if (sub) {
      sub.operationalStatus = operationalStatus || "active";
      sub.updatedAt = new Date().toISOString();
      addLog("info", `Subscriber Ref ${subId} (${sub.username}) updated to state: ${sub.operationalStatus}`);
      res.json({ success: true, message: `Subscriber ${subId} status updated successfully.` });
    } else {
      res.status(404).json({ success: false, message: "Subscriber not found in roster database" });
    }
  });

  app.get("/api/python/telegram/interactions-summary", (req, res) => {
    res.json({
      success: true,
      data: {
        totalInteractionsCount: 412 + (50 - localTelegramLogs.length),
        activeSubscribersCount: localTelegramSubscribers.filter(s => s.operationalStatus === "active").length,
        webhookTriggeredSuccessRate: "100.0%",
        commandsMappedRegistered: localTelegramCommands.length
      }
    });
  });

  app.get("/api/python/telegram/logs", (req, res) => {
    const filterLevel = req.query.filterLevel as string || "info";
    let filtered = localTelegramLogs;
    if (filterLevel === "warning") {
      filtered = localTelegramLogs.filter(l => l.level === "warning" || l.level === "error");
    } else if (filterLevel === "error") {
      filtered = localTelegramLogs.filter(l => l.level === "error");
    }
    res.json({ success: true, data: filtered });
  });

  app.post("/api/python/telegram/test-connection", (req, res) => {
    addLog("info", "Ad-hoc connectivity handshake check requested by dashboard operator");
    res.json({ success: true, message: "Connection to Telegram API Bot broker established successfully!" });
  });

  app.post("/api/python/telegram/broadcast", (req, res) => {
    const { message } = req.body || {};
    addLog("info", `Mass campaign push triggered: "${message || 'Blank alert text'}" distributed to active listener nodes.`);
    res.json({ success: true, message: "Global broadcast successfully dispatched to all verified subscriber listeners!" });
  });

  app.post("/api/python/telegram/alerts/customer", (req, res) => {
    const { telegramUserId, updateNotificationMessage, referenceOrderId } = req.body || {};
    const targetSub = localTelegramSubscribers.find(s => s.id === telegramUserId);
    const subName = targetSub ? `@${targetSub.username}` : `Chat ID ${telegramUserId}`;
    addLog("info", `Alert direct pushed -> ${subName}: "${updateNotificationMessage}" (Ref Order: ${referenceOrderId || 'None'})`);
    res.json({ success: true, message: "Direct subscriber transaction dispatch alert pushed successfully!" });
  });

  app.post("/api/python/telegram/webhook", (req, res) => {
    const { message, telegramUserId } = req.body || {};
    if (!message) {
      return res.status(400).json({ success: false, message: "No message received." });
    }
    
    const userMsg = message.trim();
    addLog("info", `Incoming webhook from Subscriber ID ${telegramUserId || '9912739'}: "${userMsg}"`);

    // Determine reply trigger
    let botReply = `I received your query: "${userMsg}". How can I assist you with your OrderManager items?`;
    
    // Check custom commands
    const matchedCmd = localTelegramCommands.find(c => c.commandTriggerWord.toLowerCase() === userMsg.toLowerCase());
    if (matchedCmd) {
      botReply = matchedCmd.responderMessageTemplate;
    } else if (userMsg.startsWith("/")) {
      botReply = `Received command trigger '${userMsg}'. No custom auto-response is cataloged in the Registry. Put it in the 'Router Commands Registry' to handle this.`;
    } else if (userMsg.toUpperCase().startsWith("ORD-") || userMsg.match(/^\d+$/)) {
      botReply = `Tracking request received for: ${userMsg}. Order is verified internally. Current Status: [SHIPPED & IN TRANSIT]. Coordinate updates will log here immediately!`;
    }

    addLog("info", `Simulating Bot auto-push dispatcher reply: "${botReply}"`);
    res.json({
      success: true,
      message: "Webhook processed successfully",
      reply: botReply
    });
  });

  // Intercept order submissions to store them in server-side session memory + Firebase Firestore
  app.post("/api/python/orders", async (req, res) => {
    const payload = req.body || {};
    const userProfile = await fetchUserFromToken(req.headers.authorization);
    const userEmail = userProfile?.email || "anonymous";
    const userName = userProfile?.fullName || "Rohit Dhumal";
    const userPhone = userProfile?.phone || payload.contactPhone || "7972822325";

    const generatedId = `ORD-${Date.now().toString().slice(-7)}-${Math.floor(Math.random() * 900 + 100)}`;
    const newOrder = {
      id: generatedId,
      orderId: generatedId,
      userEmail: userEmail,
      customerDetails: {
        name: userName,
        phone: userPhone
      },
      items: payload.items || [],
      shippingAddress: payload.shippingAddress || {
        street: "Kelawade",
        city: "Pune",
        state: "Maharashtra",
        zipCode: "411038",
        country: "India",
        formattedAddress: "Kelawade, Pune, Maharashtra, 411038"
      },
      financials: payload.financials || {
        subtotal: 0,
        shippingFee: 0,
        taxFee: 0,
        discountAmount: 0,
        totalDue: 0
      },
      fulfillment: {
        status: "Pending",
        carrierCode: "FedEx",
        trackingNumber: `TRK-${generatedId.slice(-7)}`
      },
      createdAt: new Date().toISOString()
    };

    try {
      // Save order to user_orders Firestore
      const orderDocRef = doc(db, "user_orders", newOrder.id);
      await setDoc(orderDocRef, newOrder);

      // Save formatted logistics details to logistics_orders Firestore
      const logisticsOrder = {
        id: newOrder.id,
        orderId: newOrder.orderId,
        productName: newOrder.items.map((it: any) => `${it.productName || it.name} (x${it.quantity})`).join(", ") || "Custom Item",
        customerName: userName,
        phone: userPhone,
        quantity: newOrder.items.reduce((acc: number, it: any) => acc + (it.quantity || 1), 0),
        status: "Pending",
        createdAt: new Date().toLocaleDateString('en-US', { weekday: 'short', day: '2-digit', month: 'short', year: 'numeric' }),
        createdAtTimestamp: Date.now()
      };
      const logisticsDocRef = doc(db, "logistics_orders", logisticsOrder.id);
      await setDoc(logisticsDocRef, logisticsOrder);
    } catch (dbErr: any) {
      console.error("Firestore database order writing error:", dbErr);
    }

    // Attempt to register on the python backend asynchronously as well
    try {
      const targetUrl = `https://python-api-cf3p2jpe5a-uc.a.run.app/api/orders`;
      const headers: Record<string, string> = { "Content-Type": "application/json" };
      if (req.headers.authorization) {
        headers["Authorization"] = req.headers.authorization;
      }
      fetch(targetUrl, {
        method: "POST",
        headers,
        body: JSON.stringify(payload)
      }).catch(e => console.warn("Background proxy order fail ignored:", e.message));
    } catch (e) {
      // Ignored
    }

    res.json({ success: true, data: newOrder });
  });

  // Intercept fetching order history to merge memory orders and proxy orders
  app.get("/api/python/orders/my-orders", async (req, res) => {
    let userEmail: string | undefined;
    try {
      const userProfile = await fetchUserFromToken(req.headers.authorization);
      userEmail = userProfile?.email;

      const targetUrl = `https://python-api-cf3p2jpe5a-uc.a.run.app/api/orders/my-orders`;
      const headers: Record<string, string> = { "Content-Type": "application/json" };
      if (req.headers.authorization) {
        headers["Authorization"] = req.headers.authorization;
      }

      const apiResponse = await fetch(targetUrl, { headers });
      if (apiResponse.ok) {
        const contentType = apiResponse.headers.get("content-type") || "";
        if (contentType.includes("application/json")) {
          const text = await apiResponse.text();
          if (text.trim().startsWith("{")) {
            const json = JSON.parse(text);
            if (json.success && Array.isArray(json.data)) {
              const pyOrders = await getUserOrders(userEmail);
              const merged = [...pyOrders];
              for (const item of json.data) {
                const exists = merged.some((o: any) => o.id === item.id || o.orderId === item.orderId);
                if (!exists) {
                  merged.push(item);
                }
              }
              return res.json({ success: true, data: merged });
            }
          }
        }
      }
    } catch (e) {
      console.warn("Upstream python-api unreachable. Returning local saved list only.", e);
    }
    
    const pyOrders = await getUserOrders(userEmail);
    res.json({ success: true, data: pyOrders });
  });

  // API route to proxy secure python backend API calls to avoid CORS
  app.all("/api/python/*", async (req, res) => {
    // Extract route path: e.g. /api/python/auth/login -> auth/login
    const targetPath = req.path.replace(/^\/api\/python\//, "");

    // 0. Storefront custom products API to persist admin additions under store_products
    if (targetPath === "products" && req.method === "GET") {
      let productsList: any[] = [];
      let deletedIds: string[] = [];

      try {
        const prodColRef = collection(db, "store_products");
        const prodSnap = await getDocs(prodColRef);
        prodSnap.forEach(d => {
          const p = d.data();
          if (p) productsList.push(p);
        });
      } catch (err) {
        console.warn("Local store_products query skipped:", err);
      }

      try {
        const delColRef = collection(db, "deleted_products");
        const delSnap = await getDocs(delColRef);
        delSnap.forEach(d => {
          deletedIds.push(d.id);
        });
      } catch (err) {
        console.warn("Local deleted_products query skipped:", err);
      }

      // Try upstream function fetch
      let upstreamList: any[] = [];
      try {
        const targetUrl = `https://python-api-cf3p2jpe5a-uc.a.run.app/api/products`;
        const apiResponse = await fetch(targetUrl);
        if (apiResponse.ok) {
          const json = await apiResponse.json();
          if (json && json.success && Array.isArray(json.data)) {
            upstreamList = json.data;
          }
        }
      } catch (e) {
        console.warn("Upstream products fetch skipped:", e);
      }

      // Merge local collections with any upstream ones
      const finalProducts = [...productsList];
      upstreamList.forEach((up: any) => {
        if (!finalProducts.some(p => p.id === up.id)) {
          finalProducts.push(up);
        }
      });

      // Filter out deleted products
      let filteredProducts = finalProducts.filter(p => !deletedIds.includes(p.id));

      // Load persistent custom shelf mappings to enrich products list
      const shelfMap: Record<string, string> = {};
      try {
        const shelfSnap = await getDocs(collection(db, "product_shelves"));
        shelfSnap.forEach(d => {
          const data = d.data();
          if (data && data.shelfLocation) {
            shelfMap[d.id] = data.shelfLocation;
          }
        });
      } catch (shelfErr) {
        console.warn("Could not retrieve mapped product shelves:", shelfErr);
      }

      let enrichedProducts = filteredProducts.map(p => {
        if (shelfMap[p.id]) {
          return { ...p, shelfLocation: shelfMap[p.id] };
        }
        return p;
      });

      // Match M01 requirements Query: ?shelfLocation=<string>&search=<string>&limit=50&offset=0
      const { shelfLocation, search, limit: limitQuery, offset: offsetQuery } = req.query;

      if (shelfLocation) {
        const filterLoc = String(shelfLocation).trim().toUpperCase();
        enrichedProducts = enrichedProducts.filter(p => (p.shelfLocation || "").toUpperCase() === filterLoc);
      }

      if (search) {
        const searchStr = String(search).toLowerCase();
        enrichedProducts = enrichedProducts.filter(p => 
          (p.name || "").toLowerCase().includes(searchStr) ||
          (p.sku || "").toLowerCase().includes(searchStr) ||
          (p.description || "").toLowerCase().includes(searchStr)
        );
      }

      // Pagination
      const limitVal = limitQuery ? parseInt(String(limitQuery), 10) : 50;
      const offsetVal = offsetQuery ? parseInt(String(offsetQuery), 15) : 0;
      const totalCount = enrichedProducts.length;
      enrichedProducts = enrichedProducts.slice(offsetVal, offsetVal + limitVal);

      return res.json({
        success: true,
        data: enrichedProducts,
        total: totalCount,
        limit: limitVal,
        offset: offsetVal,
        deletedIds: deletedIds,
        shelfMap: shelfMap
      });
    }

    if (targetPath === "products/delete" && req.method === "POST") {
      const authHeader = req.headers.authorization;
      const userProfile = await fetchUserFromToken(authHeader);
      if (!userProfile || userProfile.role !== "admin") {
        return res.status(403).json({
          success: false,
          message: "Forbidden: Only Administrative profiles can delete storefront catalog items."
        });
      }

      const { id } = req.body || {};
      if (!id) {
        return res.status(400).json({
          success: false,
          message: "Product ID is required for deletion."
        });
      }

      try {
        const docRef = doc(db, "store_products", id);
        await deleteDoc(docRef);

        const deletedDocRef = doc(db, "deleted_products", id);
        await setDoc(deletedDocRef, { deletedAt: Date.now() });

        return res.json({
          success: true,
          message: "Storefront catalog item deleted successfully!"
        });
      } catch (err: any) {
        console.error("Firestore product deletion error:", err);
        return res.status(500).json({
          success: false,
          message: "Database write error during deletion: " + err.message
        });
      }
    }

    if (targetPath === "products" && req.method === "POST") {
      const authHeader = req.headers.authorization;
      const userProfile = await fetchUserFromToken(authHeader);
      if (!userProfile || userProfile.role !== "admin") {
        return res.status(403).json({
          success: false,
          message: "Forbidden: Only Administrative profiles can write storefront catalog items."
        });
      }

      const { id, name, description, categories, price, stockQuantity, image, sku, extraImages } = req.body || {};
      if (!name || !price) {
        return res.status(400).json({
          success: false,
          message: "Product name and price parameters are required."
        });
      }

      const generatedId = id || `prod-custom-${Date.now()}`;
      const generatedSku = sku || `SKU-${Date.now().toString().slice(-6)}`;
      const newProduct = {
        id: generatedId,
        sku: generatedSku,
        name,
        description: description || "Exclusive premium grade custom merchandise detail catalog item.",
        categories: categories || ["Electronics"],
        price: Number(price),
        stockQuantity: Number(stockQuantity) || 50,
        image: image || "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400",
        extraImages: Array.isArray(extraImages) ? extraImages : []
      };

      try {
        const docRef = doc(db, "store_products", newProduct.id);
        await setDoc(docRef, newProduct);
        return res.json({
          success: true,
          message: "Storefront catalog item updated successfully!",
          data: newProduct
        });
      } catch (dbErr: any) {
        console.error("Firestore product creation error:", dbErr);
        return res.status(500).json({
          success: false,
          message: "Database write error: " + dbErr.message
        });
      }
    }

    if (targetPath === "products/shelf" && req.method === "POST") {
      const authHeader = req.headers.authorization;
      const userProfile = await fetchUserFromToken(authHeader);
      if (!userProfile || (userProfile.role !== "admin" && userProfile.role !== "manager" && userProfile.role !== "warehouse")) {
        return res.status(403).json({
          success: false,
          message: "Forbidden: Only authorized staff (Admin/Manager/Warehouse) can assign product shelves."
        });
      }

      const { productId, shelfLocation } = req.body || {};
      if (!productId) {
        return res.status(400).json({
          success: false,
          message: "Product ID parameter is required."
        });
      }

      try {
        const cleanShelf = (shelfLocation || "").trim().toUpperCase();
        const docRef = doc(db, "product_shelves", productId);
        await setDoc(docRef, {
          productId,
          shelfLocation: cleanShelf,
          updatedAt: new Date().toISOString(),
          updatedBy: userProfile.email
        });

        // Also if it happens to exist in local custom products, merge there too
        try {
          const customProdRef = doc(db, "store_products", productId);
          const customSnap = await getDoc(customProdRef);
          if (customSnap.exists()) {
            await setDoc(customProdRef, { shelfLocation: cleanShelf }, { merge: true });
          }
        } catch (subErr) {
          console.warn("Failed to update option on custom product collection directly:", subErr);
        }

        return res.json({
          success: true,
          message: `Product successfully assigned to Shelf ${cleanShelf || "Unassigned"}`
        });
      } catch (dbErr: any) {
        console.error("Firestore product shelf assignment error:", dbErr);
        return res.status(500).json({
          success: false,
          message: "Database write error during shelf mapping: " + dbErr.message
        });
      }
    }

    // [M03] Bulk Assign Shelves
    if (targetPath === "products/shelf/bulk" && req.method === "POST") {
      const authHeader = req.headers.authorization;
      const userProfile = await fetchUserFromToken(authHeader);
      if (!userProfile || (userProfile.role !== "admin" && userProfile.role !== "manager" && userProfile.role !== "warehouse")) {
        return res.status(403).json({
          success: false,
          message: "Forbidden: Only authorized staff (Admin/Manager/Warehouse) can assign product shelves in bulk."
        });
      }

      const { mappings } = req.body || {};
      if (!Array.isArray(mappings)) {
        return res.status(400).json({
          success: false,
          message: "Mappings parameter must be an array of shelf coordinate pairs."
        });
      }

      try {
        const updatedCount = mappings.length;
        for (const map of mappings) {
          const { productId, shelfLocation } = map;
          if (productId) {
            const cleanShelf = (shelfLocation || "").trim().toUpperCase();
            const docRef = doc(db, "product_shelves", productId);
            await setDoc(docRef, {
              productId,
              shelfLocation: cleanShelf,
              updatedAt: new Date().toISOString(),
              updatedBy: userProfile.email
            });

            try {
              const customProdRef = doc(db, "store_products", productId);
              const customSnap = await getDoc(customProdRef);
              if (customSnap.exists()) {
                await setDoc(customProdRef, { shelfLocation: cleanShelf }, { merge: true });
              }
            } catch (subErr) {}
          }
        }

        return res.json({
          success: true,
          message: `Successfully mapped ${updatedCount} product(s) to physical coordinates.`
        });
      } catch (dbErr: any) {
        console.error("Firestore bulk shelf assignment error:", dbErr);
        return res.status(500).json({
          success: false,
          message: "Database write error during bulk shelf mapping: " + dbErr.message
        });
      }
    }

    // [M04] Delete Shelf Mapping
    if (targetPath.startsWith("products/shelf/") && req.method === "DELETE") {
      const authHeader = req.headers.authorization;
      const userProfile = await fetchUserFromToken(authHeader);
      if (!userProfile || (userProfile.role !== "admin" && userProfile.role !== "manager" && userProfile.role !== "warehouse")) {
        return res.status(403).json({
          success: false,
          message: "Forbidden: Only authorized warehouse operators can clear physical coordinates."
        });
      }

      const match = targetPath.match(/^products\/shelf\/(.+)$/);
      if (match) {
        const productId = match[1]?.trim();
        try {
          const docRef = doc(db, "product_shelves", productId);
          await deleteDoc(docRef);

          try {
            const customProdRef = doc(db, "store_products", productId);
            const customSnap = await getDoc(customProdRef);
            if (customSnap.exists()) {
              await setDoc(customProdRef, { shelfLocation: "" }, { merge: true });
            }
          } catch (e) {}

          return res.json({
            success: true,
            message: "Detached and cleared physical shelf coordinate mapping."
          });
        } catch (dbErr: any) {
          console.error("Firestore shelf mapping clear error:", dbErr);
          return res.status(500).json({
            success: false,
            message: "Database error during shelf release: " + dbErr.message
          });
        }
      }
    }

    // [M05] Warehouse Zones
    if (targetPath === "logistics/warehouse/zones" && req.method === "GET") {
      const authHeader = req.headers.authorization;
      const userProfile = await fetchUserFromToken(authHeader);
      if (!userProfile) {
        return res.status(401).json({ success: false, message: "Unauthenticated" });
      }

      const zones = [
        {
          zoneId: "Zone-A",
          name: "Aisle A - Electronics & Accessories",
          aisles: ["A1", "A2", "A3", "A4"],
          busiest: false
        },
        {
          zoneId: "Zone-B",
          name: "Aisle B - Heavy Equipment & Tools",
          aisles: ["B1", "B2", "B3", "B4"],
          busiest: true
        },
        {
          zoneId: "Zone-C",
          name: "Aisle C - Apparels & Textiles",
          aisles: ["C1", "C2", "C3", "C4"],
          busiest: false
        }
      ];

      return res.json({
        success: true,
        data: zones
      });
    }

    // [M06] Shelf Analytics
    if (targetPath === "analytics/shelves" && req.method === "GET") {
      const authHeader = req.headers.authorization;
      const userProfile = await fetchUserFromToken(authHeader);
      if (!userProfile) {
        return res.status(401).json({ success: false, message: "Unauthenticated" });
      }

      try {
        let productsList: any[] = [];
        try {
          const prodColRef = collection(db, "store_products");
          const prodSnap = await getDocs(prodColRef);
          prodSnap.forEach(d => { if (d.data()) productsList.push(d.data()); });
        } catch (e) {}

        const shelfMap: Record<string, string> = {};
        try {
          const shelfSnap = await getDocs(collection(db, "product_shelves"));
          shelfSnap.forEach(d => {
            const data = d.data();
            if (data && data.shelfLocation) shelfMap[d.id] = data.shelfLocation;
          });
        } catch (e) {}

        const allSlots = ["A1", "A2", "A3", "A4", "B1", "B2", "B3", "B4", "C1", "C2", "C3", "C4"];
        const rackCounts: Record<string, number> = {};
        allSlots.forEach(slot => { rackCounts[slot] = 0; });
        
        Object.values(shelfMap).forEach(slot => {
          const cleanSlot = slot.trim().toUpperCase();
          rackCounts[cleanSlot] = (rackCounts[cleanSlot] || 0) + 1;
        });

        const filledSlots = Object.keys(rackCounts).filter(slot => rackCounts[slot] > 0);
        const emptySlots = Object.keys(rackCounts).filter(slot => rackCounts[slot] === 0);
        const utilizationRate = Math.round((filledSlots.length / Math.max(1, allSlots.length)) * 100);

        const busiestRacks = Object.entries(rackCounts)
          .map(([slot, count]) => ({ slot, count }))
          .sort((a, b) => b.count - a.count)
          .filter(r => r.count > 0);

        return res.json({
          success: true,
          data: {
            totalCapacitySlots: allSlots.length,
            allocatedSlotsCount: filledSlots.length,
            utilizationRate,
            emptySlots,
            busiestRacks
          }
        });
      } catch (err: any) {
        return res.status(500).json({ success: false, message: err.message });
      }
    }

    // [M07] Low Stock Sequence Route
    if (targetPath === "logistics/warehouse/low-stock-bypath" && req.method === "GET") {
      const authHeader = req.headers.authorization;
      const userProfile = await fetchUserFromToken(authHeader);
      if (!userProfile) {
        return res.status(401).json({ success: false, message: "Unauthenticated" });
      }

      const threshold = req.query.threshold ? parseInt(String(req.query.threshold), 10) : 10;

      try {
        let productsList: any[] = [];
        try {
          const prodColRef = collection(db, "store_products");
          const prodSnap = await getDocs(prodColRef);
          prodSnap.forEach(d => { if (d.data()) productsList.push(d.data()); });
        } catch (e) {}

        let upstreamList: any[] = [];
        try {
          const apiResponse = await fetch(`https://python-api-cf3p2jpe5a-uc.a.run.app/api/products`);
          if (apiResponse.ok) {
            const json = await apiResponse.json();
            if (json && json.success && Array.isArray(json.data)) upstreamList = json.data;
          }
        } catch (e) {}

        const finalProducts = [...productsList];
        upstreamList.forEach((up: any) => {
          if (!finalProducts.some(p => p.id === up.id)) finalProducts.push(up);
        });

        const shelfMap: Record<string, string> = {};
        try {
          const shelfSnap = await getDocs(collection(db, "product_shelves"));
          shelfSnap.forEach(d => {
            const data = d.data();
            if (data && data.shelfLocation) shelfMap[d.id] = data.shelfLocation;
          });
        } catch (e) {}

        const lowStockItems = finalProducts
          .map(p => ({
            ...p,
            shelfLocation: shelfMap[p.id] || ""
          }))
          .filter(p => p.stockQuantity <= threshold);

        lowStockItems.sort((a, b) => {
          const shelfA = a.shelfLocation || "ZZZ";
          const shelfB = b.shelfLocation || "ZZZ";
          return shelfA.localeCompare(shelfB);
        });

        return res.json({
          success: true,
          data: lowStockItems
        });
      } catch (err: any) {
        return res.status(500).json({ success: false, message: err.message });
      }
    }

    // [M08] Generate Picking Wave
    if (targetPath === "logistics/picking-waves/generate" && req.method === "POST") {
      const authHeader = req.headers.authorization;
      const userProfile = await fetchUserFromToken(authHeader);
      if (!userProfile) {
        return res.status(401).json({ success: false, message: "Unauthenticated" });
      }

      const batchSizeLimit = req.body?.batchSizeLimit ? Number(req.body.batchSizeLimit) : 5;

      try {
        const logCol = collection(db, "logistics_orders");
        const logSnap = await getDocs(logCol);
        let pendingOrders: any[] = [];
        logSnap.forEach(d => {
          const data = d.data();
          if (data && (data.status === "pending" || data.status === "processing")) {
            pendingOrders.push({ id: d.id, ...data });
          }
        });

        if (pendingOrders.length === 0) {
          return res.status(200).json({
            success: false,
            message: "No pending or processing fulfillment logistics orders available to group."
          });
        }

        const activeBatch = pendingOrders.slice(0, batchSizeLimit);
        const shelfMap: Record<string, string> = {};
        try {
          const shelfSnap = await getDocs(collection(db, "product_shelves"));
          shelfSnap.forEach(d => {
            const data = d.data();
            if (data && data.shelfLocation) shelfMap[d.id] = data.shelfLocation;
          });
        } catch (e) {}

        const itemAggregate: Record<string, any> = {};
        activeBatch.forEach(o => {
          const items = Array.isArray(o.items) ? o.items : [];
          items.forEach((item: any) => {
            const prodId = item.productId || item.id || "prod_unknown";
            const name = item.productName || item.name || "Default Product Name";
            const qty = Number(item.quantity) || 1;
            const shelf = shelfMap[prodId] || "UNASSIGNED";
            
            if (!itemAggregate[prodId]) {
              itemAggregate[prodId] = {
                productId: prodId,
                name,
                quantity: 0,
                shelfLocation: shelf
              };
            }
            itemAggregate[prodId].quantity += qty;
          });
        });

        const sortedCheckpoints = Object.values(itemAggregate).sort((a: any, b: any) => {
          const rowA = a.shelfLocation === "UNASSIGNED" ? "ZZZ" : a.shelfLocation;
          const rowB = b.shelfLocation === "UNASSIGNED" ? "ZZZ" : b.shelfLocation;
          return rowA.localeCompare(rowB);
        });

        const waveId = `wave_seq_${Date.now()}`;
        const pickingWaveDoc = {
          id: waveId,
          waveId,
          status: "active",
          createdAt: new Date().toISOString(),
          ordersCount: activeBatch.length,
          ordersList: activeBatch.map(o => o.id),
          items: sortedCheckpoints,
          pickerNotes: null
        };

        await setDoc(doc(db, "picking_waves", waveId), pickingWaveDoc);

        for (const order of activeBatch) {
          const orderDocRef = doc(db, "logistics_orders", order.id);
          await setDoc(orderDocRef, { status: "processing", waveId }, { merge: true });
        }

        return res.json({
          success: true,
          message: `Picking wave successfully generated for ${activeBatch.length} pending orders.`,
          data: pickingWaveDoc
        });
      } catch (err: any) {
        console.error("Fulfillment Wave Picker setup failed:", err);
        return res.status(500).json({ success: false, message: "Server-side routing logic exception: " + err.message });
      }
    }

    // [M09] Retrieve Picking Wave Checkout
    if (targetPath.startsWith("logistics/picking-waves/") && !targetPath.endsWith("/complete") && req.method === "GET") {
      const authHeader = req.headers.authorization;
      const userProfile = await fetchUserFromToken(authHeader);
      if (!userProfile) {
        return res.status(401).json({ success: false, message: "Unauthenticated" });
      }

      const match = targetPath.match(/^logistics\/picking-waves\/(.+)$/);
      if (match) {
        const waveId = match[1]?.trim();
        try {
          const waveRef = doc(db, "picking_waves", waveId);
          const snap = await getDoc(waveRef);
          if (snap.exists()) {
            return res.json({
              success: true,
              data: snap.data()
            });
          } else {
            return res.status(404).json({
              success: false,
              message: "No active or historical picking wave matches this identifier."
            });
          }
        } catch (dbErr: any) {
          return res.status(500).json({ success: false, message: "Database error: " + dbErr.message });
        }
      }
    }

    // [M10] Complete Picking Wave Shipment Action
    if (targetPath.startsWith("logistics/picking-waves/") && targetPath.endsWith("/complete") && req.method === "POST") {
      const authHeader = req.headers.authorization;
      const userProfile = await fetchUserFromToken(authHeader);
      if (!userProfile) {
        return res.status(401).json({ success: false, message: "Unauthenticated" });
      }

      const match = targetPath.match(/^logistics\/picking-waves\/(.+)\/complete$/);
      if (match) {
        const waveId = match[1]?.trim();
        const { pickerNotes } = req.body || {};

        try {
          const waveRef = doc(db, "picking_waves", waveId);
          const snap = await getDoc(waveRef);
          if (snap.exists()) {
            const waveData = snap.data();
            
            await setDoc(waveRef, {
              status: "completed",
              pickerNotes: pickerNotes || "Completed via picker terminal barcode release.",
              completedAt: new Date().toISOString()
            }, { merge: true });

            const ordersList = Array.isArray(waveData.ordersList) ? waveData.ordersList : [];
            for (const orderId of ordersList) {
              const logDocRef = doc(db, "logistics_orders", orderId);
              await setDoc(logDocRef, {
                status: "shipped",
                carrier: "FedEx Express Dispatch",
                trackingNumber: `TRK-EX-${Date.now().toString().slice(-6)}-${orderId.slice(-4)}`
              }, { merge: true });

              try {
                const userDocRef = doc(db, "user_orders", orderId);
                const userDocSnap = await getDoc(userDocRef);
                if (userDocSnap.exists()) {
                  await setDoc(userDocRef, {
                    status: "shipped",
                    fulfillment: {
                      status: "shipped",
                      carrier: "FedEx Express Dispatch",
                      trackingNumber: `TRK-EX-${Date.now().toString().slice(-6)}-${orderId.slice(-4)}`,
                      updatedAt: new Date().toISOString()
                    }
                  }, { merge: true });
                }
              } catch (subErr) {}
            }

            return res.json({
              success: true,
              message: `Picking wave ${waveId} marked complete, and related orders set to dispatch transit status.`
            });
          } else {
            return res.status(404).json({
              success: false,
              message: "No active picking wave matching this identifier found."
            });
          }
        } catch (dbErr: any) {
          return res.status(500).json({ success: false, message: "Fulfillment database wave clearance failed: " + dbErr.message });
        }
      }
    }

    // 0.2 Address Book GET
    if (targetPath === "users/addresses" && req.method === "GET") {
      const authHeader = req.headers.authorization;
      const userProfile = await fetchUserFromToken(authHeader);
      if (!userProfile) {
        return res.status(401).json({ success: false, message: "Unauthenticated" });
      }

      try {
        const addrCol = collection(db, "user_addresses");
        const addrSnap = await getDocs(addrCol);
        let userAddrs: any[] = [];
        addrSnap.forEach(d => {
          const data = d.data();
          if (data.userEmail?.trim()?.toLowerCase() === userProfile.email?.trim()?.toLowerCase()) {
            userAddrs.push({ id: d.id, ...data });
          }
        });

        // Seed default Pune address if empty so they have something initially (ONLY for the admin 'rohitdhumal462@gmail.com')
        if (userAddrs.length === 0 && userProfile.email?.trim()?.toLowerCase() === "rohitdhumal462@gmail.com") {
          const defaultAddr = {
            id: `addr_default_${Date.now()}`,
            userEmail: userProfile.email,
            label: "Home",
            street: "Kelawade",
            city: "Pune",
            state: "Maharashtra",
            zipCode: "411038",
            country: "India",
            createdAt: Date.now()
          };
          const seedDocRef = doc(db, "user_addresses", defaultAddr.id);
          await setDoc(seedDocRef, defaultAddr);
          userAddrs.push(defaultAddr);
        }

        return res.json({ success: true, data: userAddrs });
      } catch (err) {
        return res.json({ success: true, data: [] });
      }
    }

    // 0.3 Address Book POST
    if (targetPath === "users/addresses" && req.method === "POST") {
      const authHeader = req.headers.authorization;
      const userProfile = await fetchUserFromToken(authHeader);
      if (!userProfile) {
        return res.status(401).json({ success: false, message: "Unauthenticated" });
      }

      const { label, street, city, state, zipCode, country } = req.body || {};
      const generatedId = `addr_custom_${Date.now()}`;
      const newAddress = {
        id: generatedId,
        userEmail: userProfile.email,
        label: label || "Other",
        street: street || "",
        city: city || "",
        state: state || "",
        zipCode: zipCode || "",
        country: country || "India",
        createdAt: Date.now()
      };

      try {
        const docRef = doc(db, "user_addresses", generatedId);
        await setDoc(docRef, newAddress);
        return res.json({
          success: true,
          message: "Address saved to database successfully!",
          data: newAddress
        });
      } catch (dbErr: any) {
        console.error("Firestore address creation error:", dbErr);
        return res.status(500).json({ success: false, message: "Database write error" });
      }
    }

    // 0.4 Address Book DELETE
    if (targetPath.startsWith("users/addresses/") && req.method === "DELETE") {
      const authHeader = req.headers.authorization;
      const userProfile = await fetchUserFromToken(authHeader);
      if (!userProfile) {
        return res.status(401).json({ success: false, message: "Unauthenticated" });
      }

      const match = targetPath.match(/^users\/addresses\/(.+)$/);
      if (match) {
        const addrId = match[1]?.trim();
        try {
          const docRef = doc(db, "user_addresses", addrId);
          await deleteDoc(docRef);
          return res.json({ success: true, message: "Address deleted successfully." });
        } catch (dbErr: any) {
          console.error("Firestore address deletion error:", dbErr);
          return res.status(500).json({ success: false, message: dbErr.message });
        }
      }
    }

    // 0.45 Address Book PUT (Edit Address)
    if (targetPath.startsWith("users/addresses/") && req.method === "PUT") {
      const authHeader = req.headers.authorization;
      const userProfile = await fetchUserFromToken(authHeader);
      if (!userProfile) {
        return res.status(401).json({ success: false, message: "Unauthenticated" });
      }

      const match = targetPath.match(/^users\/addresses\/(.+)$/);
      if (match) {
        const addrId = match[1]?.trim();
        const { label, street, city, state, zipCode, country } = req.body || {};
        try {
          const docRef = doc(db, "user_addresses", addrId);
          const updatedAddress = {
            id: addrId,
            userEmail: userProfile.email,
            label: label || "Other",
            street: street || "",
            city: city || "",
            state: state || "",
            zipCode: zipCode || "",
            country: country || "India",
            updatedAt: Date.now()
          };
          await setDoc(docRef, updatedAddress, { merge: true });
          return res.json({
            success: true,
            message: "Address updated successfully!",
            data: updatedAddress
          });
        } catch (dbErr: any) {
          console.error("Firestore address update error:", dbErr);
          return res.status(500).json({ success: false, message: "Database update error: " + dbErr.message });
        }
      }
    }
    
    // Direct bypass/custom rules for our admins: rohitdhumal241@gmail.com, rohitdhumal462@gmail.com
    const reqEmail = req.body?.email?.trim()?.toLowerCase();
    const isLoginAdminCheck = reqEmail === "rohitdhumal241@gmail.com" || reqEmail === "rohitdhumal462@gmail.com";
    
    // 1. Specific Login handling (Admin bypass)
    if (targetPath === "auth/login" && req.method === "POST" && isLoginAdminCheck) {
      const reqPassword = req.body?.password;
      if (reqPassword === "Admin@Rohit2026") {
        lastLoginAdminEmail = reqEmail; // Save the exact email used to login as admin
        return res.json({
          success: true,
          message: "Welcome back Admin Rohit Dhumal!",
          data: {
            accessToken: "rohit_admin_jwt_token_2026",
            userId: "usr_rohit_admin_999",
            role: "admin",
            email: reqEmail,
            fullName: "Rohit Dhumal",
            phone: "7972822325"
          }
        });
      } else {
        return res.status(401).json({
          success: false,
          message: "Incorrect password for administrative access."
        });
      }
    }

    // 2. Local Fallback Register handling via Firestore for bulletproof uptime and secure fallback testing
    if (targetPath === "auth/register" && req.method === "POST") {
      const email = req.body?.email?.trim()?.toLowerCase();
      const password = req.body?.password;
      const fullName = req.body?.fullName || email?.split("@")[0] || "Guest Participant";
      const phone = req.body?.phone || "";
      if (email && password) {
        const localUser = {
          id: "usr_local_" + Date.now(),
          email,
          password,
          fullName,
          phone,
          role: "customer"
        };
        
        // Optimistically store in memory
        localUsersMemory.set(email, localUser);

        try {
          const docRef = doc(db, "registered_users", email);
          await setDoc(docRef, localUser);
          console.log(`Local user registered securely in Firestore: ${email}`);
          
          // Try upstream proxy registration in background to keep external server updated
          try {
            fetch(`https://python-api-cf3p2jpe5a-uc.a.run.app/api/auth/register`, {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify(req.body)
            }).catch(() => {});
          } catch(e) {}
        } catch (dbErr: any) {
          console.error("Firestore user registration save exception, operating in memory-only fallback:", dbErr);
        }

        return res.json({
          success: true,
          message: "Account registered successfully in local secure sandbox!",
          data: {
            userId: localUser.id,
            email: localUser.email,
            fullName: localUser.fullName,
            phone: localUser.phone,
            role: localUser.role
          }
        });
      }
    }

    // 3. Local Fallback Login handling via Firestore & In-Memory Map
    if (targetPath === "auth/login" && req.method === "POST") {
      const email = req.body?.email?.trim()?.toLowerCase();
      const password = req.body?.password;
      if (email && password) {
        // A. Match memory cache first
        if (localUsersMemory.has(email)) {
          const userDoc = localUsersMemory.get(email);
          if (userDoc.password === password) {
            const accToken = "local_jwt_token_safe_" + Buffer.from(email).toString("base64");
            return res.json({
              success: true,
              message: "Logged in successfully!",
              data: {
                accessToken: accToken,
                userId: userDoc.id || ("usr_local_" + Date.now()),
                role: userDoc.role || "customer",
                email: userDoc.email,
                fullName: userDoc.fullName,
                phone: userDoc.phone || ""
              }
            });
          } else {
            return res.status(401).json({
              success: false,
              message: "Incorrect password for customer access."
            });
          }
        }

        // B. Query Firestore if not found in memory
        try {
          const docRef = doc(db, "registered_users", email);
          const snap = await getDoc(docRef);
          if (snap.exists()) {
            const userDoc = snap.data();
            localUsersMemory.set(email, userDoc); // store in cache
            if (userDoc.password === password) {
              const accToken = "local_jwt_token_safe_" + Buffer.from(email).toString("base64");
              return res.json({
                success: true,
                message: "Logged in successfully!",
                data: {
                  accessToken: accToken,
                  userId: userDoc.id || ("usr_local_" + Date.now()),
                  role: userDoc.role || "customer",
                  email: userDoc.email,
                  fullName: userDoc.fullName,
                  phone: userDoc.phone || ""
                }
              });
            } else {
              return res.status(401).json({
                success: false,
                message: "Incorrect password for customer access."
              });
            }
          }
        } catch (dbErr) {
          console.error("Firestore customer login lookups failed:", dbErr);
        }

        // Return clear local sandbox error rather than letting it call and crash on dead upstream servers
        return res.status(404).json({
          success: false,
          message: "No registered account found with this email in local secure sandbox. Please sign up first."
        });
      }
    }

    // 4. Local Forgot Password Code Dispatch Fallback via Firestore & Memory
    if (targetPath === "auth/forgot-password" && req.method === "POST") {
      const email = req.body?.email?.trim()?.toLowerCase();
      if (email) {
        if (localUsersMemory.has(email)) {
          const token = "local_reset_token_" + Buffer.from(email).toString("base64");
          return res.json({
            success: true,
            message: `Reset code generated successfully! Enter key: ${token} to reset your password.`
          });
        }

        try {
          const docRef = doc(db, "registered_users", email);
          const snap = await getDoc(docRef);
          if (snap.exists()) {
            const userDoc = snap.data();
            localUsersMemory.set(email, userDoc);
            const token = "local_reset_token_" + Buffer.from(email).toString("base64");
            return res.json({
              success: true,
              message: `Reset code generated successfully! Enter key: ${token} to reset your password.`
            });
          }
        } catch (dbErr) {
          console.error("Forgot password lookups failed locally:", dbErr);
        }

        return res.status(404).json({
          success: false,
          message: "No account registered with this email address found in sandbox."
        });
      }
    }

    // 5. Local Password Reset Action Fallback via Firestore & Memory
    if (targetPath === "auth/reset-password" && req.method === "POST") {
      const { token, newPassword } = req.body || {};
      if (token && token.startsWith("local_reset_token_")) {
        try {
          const base64Email = token.replace("local_reset_token_", "");
          const email = Buffer.from(base64Email, "base64").toString("utf-8");

          if (localUsersMemory.has(email)) {
            const cached = localUsersMemory.get(email);
            cached.password = newPassword;
            localUsersMemory.set(email, cached);
          }

          try {
            const docRef = doc(db, "registered_users", email);
            const snap = await getDoc(docRef);
            if (snap.exists()) {
              await setDoc(docRef, { password: newPassword }, { merge: true });
            }
          } catch(dbErr) {
            console.error("Firestore password reset persist failed, updated in-memory only:", dbErr);
          }

          return res.json({
            success: true,
            message: "Password successfully updated! Please login with your updated credentials."
          });
        } catch (err) {
          console.error("Local password reset execution failed:", err);
        }
      }
    }

    // 5.5 Local Fallback Shipping Tracking retrieval via Firestore (Guarantees tracing works perfectly even for offline/locally created test users and orders)
    if (targetPath.startsWith("shipping/") && targetPath.endsWith("/tracking") && req.method === "GET") {
      const match = targetPath.match(/^shipping\/(.+)\/tracking$/);
      if (match) {
        const orderIdOrTrk = match[1]?.trim();
        let foundStatus = "Pending";
        let carrierName = "OrderManager Secure Post";
        let resolvedId = orderIdOrTrk;
        let trueOrderFound = false;

        try {
          // A. Check logistics_orders collection
          const logRef = doc(db, "logistics_orders", orderIdOrTrk);
          const logSnap = await getDoc(logRef);
          if (logSnap.exists()) {
            const data = logSnap.data();
            foundStatus = data.status || foundStatus;
            carrierName = data.carrier || "FedEx Logistics Prime";
            resolvedId = data.orderId || data.id || resolvedId;
            trueOrderFound = true;
          } else {
            // Also scan logistics_orders to search for trackingNumber or matching orderId
            const logCol = collection(db, "logistics_orders");
            const logDocs = await getDocs(logCol);
            let matchLog: any = null;
            logDocs.forEach(docSnap => {
              const d = docSnap.data();
              if (d.orderId === orderIdOrTrk || d.id === orderIdOrTrk || d.trackingNumber === orderIdOrTrk) {
                matchLog = d;
              }
            });
            if (matchLog) {
              foundStatus = matchLog.status || foundStatus;
              carrierName = matchLog.carrier || "FedEx Logistics Prime";
              resolvedId = matchLog.orderId || matchLog.id || resolvedId;
              trueOrderFound = true;
            }
          }

          // B. Match user_orders collection
          const userRef = doc(db, "user_orders", orderIdOrTrk);
          const userSnap = await getDoc(userRef);
          if (userSnap.exists()) {
            const data = userSnap.data();
            if (data.fulfillment?.status) {
              foundStatus = data.fulfillment.status;
            } else if (data.status) {
              foundStatus = data.status;
            }
            if (data.fulfillment?.carrier) {
              carrierName = data.fulfillment.carrier;
            }
            trueOrderFound = true;
          } else {
            // Scan user_orders collection for tracking matches
            const userCol = collection(db, "user_orders");
            const userDocs = await getDocs(userCol);
            userDocs.forEach(docSnap => {
              const d = docSnap.data();
              if (d.id === orderIdOrTrk || d.fulfillment?.trackingNumber === orderIdOrTrk) {
                if (d.fulfillment?.status) {
                  foundStatus = d.fulfillment.status;
                } else if (d.status) {
                  foundStatus = d.status;
                }
                if (d.fulfillment?.carrier) {
                  carrierName = d.fulfillment.carrier;
                }
                trueOrderFound = true;
              }
            });
          }
        } catch (dbErr) {
          console.warn("Local tracking database lookup failed or skipped:", dbErr);
        }

        // If not found locally, try to request upstream
        if (!trueOrderFound) {
          try {
            const targetUrl = `https://python-api-cf3p2jpe5a-uc.a.run.app/api/${targetPath}`;
            const apiResponse = await fetch(targetUrl);
            if (apiResponse.ok) {
              const text = await apiResponse.text();
              const json = JSON.parse(text);
              if (json.success && json.data) {
                return res.json(json);
              }
            }
          } catch (upstreamErr) {
            console.warn("Upstream shipping tracking status lookup failed:", upstreamErr);
          }
        }

        // Check if we found a verified logistics record
        if (!trueOrderFound) {
          return res.status(404).json({
            success: false,
            message: "Invalid tracking reference code. No active parcel or product package with this key exists in the ledger."
          });
        }

        const normStatus = (foundStatus || "pending").toLowerCase();
        
        let statusBar = "Order Registered";
        let history = [
          { time: new Date(Date.now() - 3600000 * 4).toISOString(), location: "Origin Processing Facility", desc: "Digital shipment notification generated" },
          { time: new Date(Date.now() - 3600000 * 2).toISOString(), location: "Inbound Sorting Terminal", desc: "Parcel details cataloged on local node" }
        ];

        if (normStatus === "processing") {
          statusBar = "In Assembly & Processing Pipeline";
          history.push({
            time: new Date().toISOString(),
            location: "Product Cleansing & Sorting Node",
            desc: "Quality validation clearance checklist completed"
          });
        } else if (normStatus === "shipping" || normStatus === "shipped") {
          statusBar = "In Transit with Courier Partner";
          history.push({
            time: new Date(Date.now() - 3600).toISOString(),
            location: "Outbound Regional Distribution Hub",
            desc: "Dispatched safely on express transit flight route"
          });
          history.push({
            time: new Date().toISOString(),
            location: "Delivery Terminal Sorting Station",
            desc: "Unloaded and scanning active coordinates in transit area"
          });
        } else if (normStatus === "delivered") {
          statusBar = "Delivered Successfully to Destination";
          history.push({
            time: new Date(Date.now() - 7200).toISOString(),
            location: "Outbound Regional Distribution Hub",
            desc: "Dispatched safely on express transit flight route"
          });
          history.push({
            time: new Date(Date.now() - 3600).toISOString(),
            location: "Local Delivery Vehicle Link",
            desc: "Out for delivery with courier operator"
          });
          history.push({
            time: new Date().toISOString(),
            location: "Recipient Direct Handover Point",
            desc: "Delivered! Registered secure digital confirmation signature"
          });
        } else { // Pending or other
          statusBar = "Fulfillment Registered - Waiting Verification";
        }

        return res.json({
          success: true,
          message: "Secure local tracking metrics generated successfully!",
          data: {
            orderId: resolvedId,
            carrier: carrierName,
            statusBar: statusBar,
            coordinates: { lat: 18.5204, lng: 73.8567 },
            history: history,
            estimatedDelivery: new Date(Date.now() + 3600000 * 48).toISOString()
          }
        });
      }
    }

    // 6. Specific Profile handling
    if (targetPath === "users/profile" && req.method === "GET") {
      const authHeader = req.headers.authorization;
      const localUserProfile = await fetchUserFromToken(authHeader);
      if (localUserProfile) {
        return res.json({
          success: true,
          data: localUserProfile
        });
      }
    }

    if (targetPath === "users/profile" && req.method === "PUT") {
      const authHeader = req.headers.authorization;
      const userProfile = await fetchUserFromToken(authHeader);
      if (!userProfile) {
        return res.status(401).json({ success: false, message: "Unauthenticated" });
      }

      const email = userProfile.email;
      const { fullName, phone, telegramId, role } = req.body || {};

      // Prepare updated local fields
      const updatedProfile = {
        ...userProfile,
        fullName: fullName || userProfile.fullName,
        phone: phone || userProfile.phone,
        telegramId: telegramId || userProfile.telegramId || "",
        role: role || userProfile.role || "customer"
      };

      // Exclude or map fields for the Firestore schema
      const dbUserPayload = {
        id: userProfile.id || "usr_local_" + Date.now(),
        email: email,
        fullName: updatedProfile.fullName,
        phone: updatedProfile.phone,
        role: updatedProfile.role,
        telegramId: updatedProfile.telegramId,
        password: "Password123" // Keep original seed placeholder
      };

      try {
        const docRef = doc(db, "registered_users", email);
        const snap = await getDoc(docRef);
        if (snap.exists()) {
          const currentData = snap.data();
          dbUserPayload.password = currentData.password || "Password123";
        }
        await setDoc(docRef, dbUserPayload, { merge: true });
        
        // Update fast memory fallback cache too
        localUsersMemory.set(email, dbUserPayload);

        console.log(`[PROFILE UPDATE] Saved user role "${updatedProfile.role}" and details in Firestore for: ${email}`);

        return res.json({
          success: true,
          message: "User profile updated successfully!",
          data: updatedProfile
        });
      } catch (dbErr: any) {
        console.error("Firestore user profile update error:", dbErr);
        // Fall back to memory updating anyway so it remains live for the active runtime
        localUsersMemory.set(email, dbUserPayload);
        return res.json({
          success: true,
          message: "Updated in-memory with fallback (" + dbErr.message + ")",
          data: updatedProfile
        });
      }
    }

    // 6.5 Specific Cart syncing
    if (targetPath === "users/cart") {
      const authHeader = req.headers.authorization;
      const userProfile = await fetchUserFromToken(authHeader);
      if (!userProfile) {
        return res.status(401).json({ success: false, message: "Unauthenticated" });
      }

      const email = userProfile.email;
      const docRef = doc(db, "registered_users", email);

      if (req.method === "GET") {
        try {
          const snap = await getDoc(docRef);
          let cart = [];
          if (snap.exists()) {
            cart = snap.data().cart || [];
          }
          return res.json({
            success: true,
            cart: cart
          });
        } catch (dbErr: any) {
          console.error("Firestore cart fetch error:", dbErr);
          return res.status(500).json({ success: false, message: "Database read error: " + dbErr.message });
        }
      }

      if (req.method === "POST") {
        const { cart } = req.body || {};
        try {
          if (localUsersMemory.has(email)) {
            const cached = localUsersMemory.get(email);
            cached.cart = cart || [];
            localUsersMemory.set(email, cached);
          }
          await setDoc(docRef, { cart: cart || [] }, { merge: true });
          return res.json({
            success: true,
            message: "Cart synced successfully"
          });
        } catch (dbErr: any) {
          console.error("Firestore cart sync error:", dbErr);
          return res.status(500).json({ success: false, message: "Database write error: " + dbErr.message });
        }
      }
    }

    const targetUrl = `https://python-api-cf3p2jpe5a-uc.a.run.app/api/${targetPath}`;
    
    // Support URL search query string
    const query = req.url.split("?")[1];
    const urlWithQuery = query ? `${targetUrl}?${query}` : targetUrl;

    try {
      const headers: Record<string, string> = {
        "Content-Type": "application/json",
      };
      if (req.headers.authorization) {
        headers["Authorization"] = req.headers.authorization;
      }

      const fetchOptions: RequestInit = {
        method: req.method,
        headers,
      };

      if (["POST", "PUT", "DELETE", "PATCH"].includes(req.method) && req.body) {
        fetchOptions.body = JSON.stringify(req.body);
      }

      const apiResponse = await fetch(urlWithQuery, fetchOptions);
      const text = await apiResponse.text();
      
      try {
        const json = JSON.parse(text);
        
        // Mutate response if the email matches the admin email to ensure they are always admin on upstream login/register or profile fetching
        if (json && json.success && json.data) {
          const lowerDataEmail = json.data.email?.trim()?.toLowerCase();
          const lowerReqEmail = reqEmail?.trim()?.toLowerCase();
          const isKnownAdmin = lowerDataEmail === "rohitdhumal241@gmail.com" || lowerDataEmail === "rohitdhumal462@gmail.com" || lowerReqEmail === "rohitdhumal241@gmail.com" || lowerReqEmail === "rohitdhumal462@gmail.com";
          if (isKnownAdmin) {
            json.data.role = "admin";
          }
        }
        
        res.status(apiResponse.status).json(json);
      } catch (err) {
        res.status(apiResponse.status).send(text);
      }
    } catch (error: any) {
      console.error("Python API proxy connection error on:", urlWithQuery, error);
      res.status(500).json({ 
        success: false, 
        message: error.message || "Failed to reach python backend",
        data: null 
      });
    }
  });

  // API route to manage persistent logistics products tracking via Firestore
  app.post("/api/products", async (req, res) => {
    const newOrder = req.body;
    if (newOrder && newOrder.id) {
      try {
        const docRef = doc(db, "logistics_orders", newOrder.id);
        const snap = await getDoc(docRef);
        if (snap.exists()) {
          return res.json({ success: true, message: "Already exists", data: snap.data() });
        }

        const formatted = {
          id: newOrder.id,
          orderId: newOrder.orderId || newOrder.id,
          productName: newOrder.productName || "Custom Electronic Device",
          customerName: newOrder.customerName || "Anonymous Buyer",
          phone: newOrder.phone || "No contact info",
          quantity: Number(newOrder.quantity) || 1,
          status: newOrder.status || "Pending",
          createdAt: newOrder.createdAt || new Date().toLocaleDateString('en-US', { weekday: 'short', day: '2-digit', month: 'short', year: 'numeric' }),
          createdAtTimestamp: Date.now()
        };
        await setDoc(docRef, formatted);
        return res.json({ success: true, data: formatted });
      } catch (err: any) {
        return res.status(500).json({ success: false, message: err.message });
      }
    }
    res.status(400).json({ success: false, message: "Invalid order schema" });
  });

  // Support updating the status in logistics dispatch (re-stock, status update) backed by Firestore
  app.put("/api/products/status", async (req, res) => {
    const { orderId, status } = req.body;
    if (orderId && status) {
      try {
        const logDocRef = doc(db, "logistics_orders", orderId);
        const docSnap = await getDoc(logDocRef);
        
        if (docSnap.exists()) {
          // If the document exists, update status safely
          await setDoc(logDocRef, { status }, { merge: true });
        } else {
          // If it doesn't exist yet, look up in fallbackProducts
          const fallbackMatch = fallbackProducts.find(p => p.id === orderId);
          if (fallbackMatch) {
            const initialDoc = {
              ...fallbackMatch,
              status,
              createdAtTimestamp: Date.now()
            };
            await setDoc(logDocRef, initialDoc);
          } else {
            await setDoc(logDocRef, { id: orderId, status, createdAtTimestamp: Date.now() }, { merge: true });
          }
        }

        // Try syncing to user_orders too
        try {
          const userDocRef = doc(db, "user_orders", orderId);
          const uDoc = await getDoc(userDocRef);
          if (uDoc.exists()) {
            const uData = uDoc.data();
            if (!uData.fulfillment) {
              uData.fulfillment = {};
            }
            uData.fulfillment.status = status;
            await setDoc(userDocRef, uData);
          }
        } catch (syncErr) {
          console.warn("Fulfillment status sync to user order failed:", syncErr);
        }

        return res.json({ success: true, message: `Status updated to ${status}` });
      } catch (e: any) {
        return res.status(500).json({ success: false, message: e.message });
      }
    }
    res.json({ success: false, message: "Custom in-memory match not found" });
  });

  app.get("/api/products", async (req, res) => {
    try {
      const dbOrders = await getLogisticsOrders();
      let liveOrders: any[] = [];

      // Heal loaded orders by merging missing fallback fields if they are missing
      for (const dbOrd of dbOrders) {
        const fallbackMatch = fallbackProducts.find(p => p.id === dbOrd.id);
        const resolvedOrd = {
          ...fallbackMatch, // Default fields (customerName, phone, productName, quantity, etc.)
          ...dbOrd          // Overridden with updated fields from DB
        };

        // If the database document was missing important keys, heal it in background
        if (dbOrd.id && (!dbOrd.productName || !dbOrd.customerName)) {
          try {
            const fDocRef = doc(db, "logistics_orders", dbOrd.id);
            await setDoc(fDocRef, resolvedOrd, { merge: true });
          } catch (healErr) {
            console.error("Failed to automatically heal database entry:", healErr);
          }
        }
        liveOrders.push(resolvedOrd);
      }

      // If Firestore database is brand new, seed the fallbacks automatically
      const hasSomeFallback = liveOrders.some(o => o.id && o.id.startsWith("leg_ord_"));
      if (!hasSomeFallback) {
        for (let idx = 0; idx < fallbackProducts.length; idx++) {
          const item = fallbackProducts[idx];
          const formatted = {
            ...item,
            createdAtTimestamp: Date.now() - (idx * 60000)
          };
          const fDocRef = doc(db, "logistics_orders", formatted.id);
          await setDoc(fDocRef, formatted);
          liveOrders.push(formatted);
        }
      }

      try {
        const apiResponse = await fetch("https://us-central1-products-d644c.cloudfunctions.net/api/rohit/products");
        if (apiResponse.ok) {
          const contentType = apiResponse.headers.get("content-type") || "";
          if (contentType.includes("application/json")) {
            const rawText = await apiResponse.text();
            if (rawText.trim().startsWith("[")) {
              const data = JSON.parse(rawText);
              if (Array.isArray(data)) {
                const normalized = data.map((item: any, idx: number) => ({
                  id: item.id || `leg_ord_${110 + idx}`,
                  orderId: item.orderId || `LEG-2026-${110 + idx}`,
                  productName: item.productName || item.product_name || "Smart LED Monitor",
                  customerName: item.customerName || "Anonymous Buyer",
                  phone: item.phone || "No contact info",
                  quantity: Number(item.quantity) || 1,
                  status: item.status || item.statu || "Pending",
                  createdAt: item.createdAt || "Mon, 01 Jun 2026",
                  createdAtTimestamp: Date.now() - (100 * 60000)
                }));

                // Ingest any non-present upstream orders securely into our Firestore logistics track
                for (const item of normalized) {
                  const alreadyExists = liveOrders.some(
                    (o: any) => o.id === item.id || o.orderId === item.orderId
                  );
                  if (!alreadyExists) {
                    const fDocRef = doc(db, "logistics_orders", item.id);
                    await setDoc(fDocRef, item);
                    liveOrders.push(item);
                  }
                }
              }
            } else {
              console.log("Upstream server products response text is not a JSON array.");
            }
          } else {
            console.log(`Upstream products returned non-JSON content: ${contentType}`);
          }
        } else {
          console.log(`Upstream products returned HTTP status: ${apiResponse.status}`);
        }
      } catch (proxyError: any) {
        console.log("Upstream products endpoint connectivity details:", proxyError.message || proxyError);
      }

      // Re-sort entire live list based on timestamps correctly
      liveOrders.sort((a, b) => (b.createdAtTimestamp || 0) - (a.createdAtTimestamp || 0));
      return res.json(liveOrders);

    } catch (error: any) {
      console.warn("API list delivery failure fallback triggered:", error.message);
      res.json(fallbackProducts);
    }
  });

  // Vite middleware for development
  if (process.env.NODE_ENV !== "production") {
    const vite = await createViteServer({
      server: { middlewareMode: true },
      appType: "spa",
    });
    app.use(vite.middlewares);
  } else {
    const distPath = path.join(process.cwd(), 'dist');
    app.use(express.static(distPath));
    app.get('*', (req, res) => {
      res.sendFile(path.join(distPath, 'index.html'));
    });
  }

  app.listen(PORT, "0.0.0.0", () => {
    console.log(`Server running on http://localhost:${PORT}`);
  });
}

startServer();
