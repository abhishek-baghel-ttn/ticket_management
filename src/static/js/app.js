/**
 * Alpine.js page components and global app state.
 */

document.addEventListener("alpine:init", () => {
  Alpine.data("toastContainer", () => ({
    toasts: [],
    nextId: 0,

    init() {
      window.addEventListener("toast", (event) => {
        this.add(event.detail.message, event.detail.type);
      });
    },

    add(message, type = "info") {
      const id = this.nextId++;
      this.toasts.push({ id, message, type });
      setTimeout(() => this.remove(id), 5000);
    },

    remove(id) {
      this.toasts = this.toasts.filter((t) => t.id !== id);
    },

    toastClass(type) {
      const map = {
        success: "bg-green-50 text-green-800 border-green-200",
        error: "bg-red-50 text-red-800 border-red-200",
        info: "bg-indigo-50 text-indigo-800 border-indigo-200",
      };
      return map[type] || map.info;
    },
  }));

  Alpine.data("loginPage", () => ({
    email: "",
    password: "",
    loading: false,
    error: "",
    fieldErrors: {},

    async submit() {
      this.loading = true;
      this.error = "";
      this.fieldErrors = {};

      const result = await window.TicketAuth.login(this.email, this.password);

      if (result.ok) {
        window.location.href = "/dashboard/";
        return;
      }

      this.error = result.detail || "Invalid email or password.";
      this.fieldErrors = result.fieldErrors;
      this.loading = false;
    },
  }));

  Alpine.data("dashboardPage", () => ({
    tickets: [],
    loading: true,
    error: "",
    count: 0,
    nextPage: null,
    previousPage: null,
    currentPage: 1,
    search: "",
    statusFilter: "",
    priorityFilter: "",
    ordering: "-updated_at",
    exporting: false,
    user: {},

    statusOptions: [
      { value: "", label: "All statuses" },
      { value: "open", label: "Open" },
      { value: "in_progress", label: "In Progress" },
      { value: "resolved", label: "Resolved" },
      { value: "closed", label: "Closed" },
      { value: "cancelled", label: "Cancelled" },
    ],

    priorityOptions: [
      { value: "", label: "All priorities" },
      { value: "low", label: "Low" },
      { value: "medium", label: "Medium" },
      { value: "high", label: "High" },
      { value: "critical", label: "Critical" },
    ],

    sortOptions: [
      { value: "-updated_at", label: "Recently updated" },
      { value: "-created_at", label: "Newest first" },
      { value: "created_at", label: "Oldest first" },
      { value: "title", label: "Title A–Z" },
      { value: "-title", label: "Title Z–A" },
      { value: "priority", label: "Priority" },
    ],

    init() {
      window.TicketAuth.requireAuth();
      this.user = window.TicketAuth.getCurrentUser();
      this.loadTickets();
    },

    buildQuery(page = 1) {
      const params = new URLSearchParams();
      params.set("page", String(page));
      if (this.search) params.set("search", this.search);
      if (this.statusFilter) params.set("status", this.statusFilter);
      if (this.priorityFilter) params.set("priority", this.priorityFilter);
      if (this.ordering) params.set("ordering", this.ordering);
      return `?${params.toString()}`;
    },

    async loadTickets(page = 1) {
      this.loading = true;
      this.error = "";

      const result = await window.TicketAPI.apiRequest(
        `/tickets/${this.buildQuery(page)}`,
      );

      if (!result.ok) {
        this.error = result.detail;
        this.loading = false;
        return;
      }

      this.tickets = result.data.results || [];
      this.count = result.data.count || 0;
      this.nextPage = result.data.next;
      this.previousPage = result.data.previous;
      this.currentPage = page;
      this.loading = false;
    },

    applyFilters() {
      this.loadTickets(1);
    },

    clearFilters() {
      this.search = "";
      this.statusFilter = "";
      this.priorityFilter = "";
      this.ordering = "-updated_at";
      this.loadTickets(1);
    },

    goToPage(page) {
      this.loadTickets(page);
    },

    canEdit(ticket) {
      return window.TicketAuth.canUpdateTicket(ticket, this.user);
    },

    formatDateTime: window.TicketUtils.formatDateTime,
    statusBadgeClass: window.TicketUtils.statusBadgeClass,
    priorityBadgeClass: window.TicketUtils.priorityBadgeClass,
    statusLabel: (s) => window.TicketAPI.STATUS_LABELS[s] || s,
    priorityLabel: (p) => window.TicketAPI.PRIORITY_LABELS[p] || p,

    async exportCsv() {
      this.exporting = true;
      try {
        await window.TicketAPI.downloadCsvExport();
        window.TicketUtils.showToast("Export downloaded.", "success");
      } catch {
        window.TicketUtils.showToast("Export failed.", "error");
      }
      this.exporting = false;
    },

    totalPages() {
      return Math.ceil(this.count / 20) || 1;
    },
  }));

  Alpine.data("ticketDetailPage", (ticketId, agentsJson) => ({
    ticketId,
    agents: JSON.parse(agentsJson || "[]"),
    ticket: null,
    comments: [],
    loading: true,
    error: "",
    user: {},

    newComment: "",
    commentLoading: false,
    commentError: "",

    showAssignModal: false,
    showStatusModal: false,
    assignSearch: "",
    selectedAssignee: null,
    assignLoading: false,
    statusLoading: false,
    selectedStatus: "",

    init() {
      window.TicketAuth.requireAuth();
      this.user = window.TicketAuth.getCurrentUser();
      this.loadTicket();
    },

    async loadTicket() {
      this.loading = true;
      this.error = "";

      const [ticketResult, commentsResult] = await Promise.all([
        window.TicketAPI.apiRequest(`/tickets/${this.ticketId}/`),
        window.TicketAPI.apiRequest(`/tickets/${this.ticketId}/comments/`),
      ]);

      if (!ticketResult.ok) {
        this.error = ticketResult.detail;
        this.loading = false;
        return;
      }

      this.ticket = ticketResult.data;
      this.comments = commentsResult.ok
        ? commentsResult.data.results || commentsResult.data || []
        : [];
      this.selectedAssignee = this.ticket.assigned_to?.id || null;
      this.loading = false;
    },

    get timeline() {
      if (!this.ticket) return [];
      const events = [
        {
          type: "created",
          label: "Ticket created",
          date: this.ticket.created_at,
          user: this.ticket.created_by?.name,
        },
        {
          type: "updated",
          label: "Last updated",
          date: this.ticket.updated_at,
          user: null,
        },
      ];

      for (const comment of this.comments) {
        events.push({
          type: "comment",
          label: "Comment added",
          date: comment.created_at,
          user: comment.created_by?.name,
          message: comment.message,
        });
      }

      return events.sort((a, b) => new Date(a.date) - new Date(b.date));
    },

    filteredAgents() {
      const q = this.assignSearch.toLowerCase();
      if (!q) return this.agents;
      return this.agents.filter(
        (a) =>
          a.name.toLowerCase().includes(q) ||
          a.email.toLowerCase().includes(q),
      );
    },

    allowedTransitions() {
      if (!this.ticket) return [];
      return window.TicketUtils.getAllowedTransitions(this.ticket.status);
    },

    canEdit() {
      return this.ticket && window.TicketAuth.canUpdateTicket(this.ticket, this.user);
    },

    canAssign() {
      return window.TicketAuth.canAssignTicket(this.user);
    },

    canComment() {
      return this.ticket && window.TicketAuth.canCommentOnTicket(this.ticket, this.user);
    },

    async submitComment() {
      if (!this.newComment.trim()) return;
      this.commentLoading = true;
      this.commentError = "";

      const result = await window.TicketAPI.apiRequest(
        `/tickets/${this.ticketId}/comments/`,
        {
          method: "POST",
          body: JSON.stringify({ message: this.newComment }),
        },
      );

      if (!result.ok) {
        this.commentError = result.detail;
        this.commentLoading = false;
        return;
      }

      this.comments.push(result.data);
      this.newComment = "";
      this.commentLoading = false;
      window.TicketUtils.showToast("Comment added.", "success");
    },

    async assignTicket() {
      this.assignLoading = true;
      const result = await window.TicketAPI.apiRequest(
        `/tickets/${this.ticketId}/assign/`,
        {
          method: "POST",
          body: JSON.stringify({ assigned_to: this.selectedAssignee }),
        },
      );

      if (!result.ok) {
        window.TicketUtils.showToast(result.detail, "error");
        this.assignLoading = false;
        return;
      }

      this.ticket = result.data;
      this.showAssignModal = false;
      this.assignLoading = false;
      window.TicketUtils.showToast("Ticket assigned.", "success");
    },

    async transitionStatus() {
      if (!this.selectedStatus) return;
      this.statusLoading = true;

      const result = await window.TicketAPI.apiRequest(
        `/tickets/${this.ticketId}/transition/`,
        {
          method: "POST",
          body: JSON.stringify({ status: this.selectedStatus }),
        },
      );

      if (!result.ok) {
        window.TicketUtils.showToast(result.detail, "error");
        this.statusLoading = false;
        return;
      }

      this.ticket = result.data;
      this.showStatusModal = false;
      this.selectedStatus = "";
      this.statusLoading = false;
      window.TicketUtils.showToast("Status updated.", "success");
    },

    formatDateTime: window.TicketUtils.formatDateTime,
    formatRelative: window.TicketUtils.formatRelative,
    statusBadgeClass: window.TicketUtils.statusBadgeClass,
    priorityBadgeClass: window.TicketUtils.priorityBadgeClass,
    getInitials: window.TicketUtils.getInitials,
    statusLabel: (s) => window.TicketAPI.STATUS_LABELS[s] || s,
    priorityLabel: (p) => window.TicketAPI.PRIORITY_LABELS[p] || p,
  }));

  Alpine.data("ticketFormPage", (ticketId) => ({
    ticketId: ticketId ? Number(ticketId) : null,
    isEdit: Boolean(ticketId),
    loading: true,
    saving: false,
    error: "",
    fieldErrors: {},
    user: {},

    form: {
      title: "",
      description: "",
      priority: "medium",
    },

    priorityOptions: [
      { value: "low", label: "Low" },
      { value: "medium", label: "Medium" },
      { value: "high", label: "High" },
      { value: "critical", label: "Critical" },
    ],

    init() {
      window.TicketAuth.requireAuth();
      this.user = window.TicketAuth.getCurrentUser();
      if (this.isEdit) {
        this.loadTicket();
      } else {
        this.loading = false;
      }
    },

    async loadTicket() {
      const result = await window.TicketAPI.apiRequest(
        `/tickets/${this.ticketId}/`,
      );

      if (!result.ok) {
        this.error = result.detail;
        this.loading = false;
        return;
      }

      const ticket = result.data;
      if (!window.TicketAuth.canUpdateTicket(ticket, this.user)) {
        this.error = "You do not have permission to edit this ticket.";
        this.loading = false;
        return;
      }

      this.form = {
        title: ticket.title,
        description: ticket.description || "",
        priority: ticket.priority,
      };
      this.loading = false;
    },

    async submit() {
      this.saving = true;
      this.error = "";
      this.fieldErrors = {};

      const method = this.isEdit ? "PATCH" : "POST";
      const path = this.isEdit ? `/tickets/${this.ticketId}/` : "/tickets/";

      const result = await window.TicketAPI.apiRequest(path, {
        method,
        body: JSON.stringify(this.form),
      });

      if (!result.ok) {
        this.error = result.detail;
        this.fieldErrors = result.fieldErrors;
        this.saving = false;
        return;
      }

      window.location.href = `/tickets/${result.data.id}/`;
    },
  }));

  Alpine.data("navBar", () => ({
    mobileOpen: false,
    user: {},

    init() {
      this.user = window.TicketAuth.getCurrentUser();
    },

    logout() {
      window.TicketAuth.logout();
    },

    roleLabel() {
      const map = {
        requestor: "Requestor",
        agent: "Agent",
        admin: "Admin",
      };
      return map[this.user.role] || this.user.role;
    },
  }));
});
