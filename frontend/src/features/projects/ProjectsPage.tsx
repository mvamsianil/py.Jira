import { useEffect, useState } from "react";
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  CircularProgress,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Stack,
  TextField,
  Typography,
} from "@mui/material";
import AddIcon from "@mui/icons-material/Add";
import FolderOutlinedIcon from "@mui/icons-material/FolderOutlined";
import { useNavigate } from "react-router-dom";
import { projectsApi, type Project } from "../../api/projects";

export default function ProjectsPage() {
  const navigate = useNavigate();
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [dialogOpen, setDialogOpen] = useState(false);
  const [saving, setSaving] = useState(false);

  const [projectKey, setProjectKey] = useState("");
  const [projectName, setProjectName] = useState("");
  const [description, setDescription] = useState("");

  const loadProjects = async () => {
    try {
      setLoading(true);
      setError("");

      const data = await projectsApi.getProjects();
      setProjects(data);
    } catch {
      setError("Unable to load projects. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadProjects();
  }, []);

  const resetForm = () => {
    setProjectKey("");
    setProjectName("");
    setDescription("");
  };

  const handleCreateProject = async () => {
    if (!projectKey.trim() || !projectName.trim()) {
      return;
    }

    try {
      setSaving(true);
      setError("");

      await projectsApi.createProject({
        project_key: projectKey.trim().toUpperCase(),
        name: projectName.trim(),
        description: description.trim() || undefined,
      });

      setDialogOpen(false);
      resetForm();
      await loadProjects();
    } catch {
      setError(
        "Unable to create project. Check the project key and try again."
      );
    } finally {
      setSaving(false);
    }
  };

  return (
    <Box>
      <Stack
        direction="row"
        justifyContent="space-between"
        alignItems="center"
        mb={3}
      >
        <Box>
          <Typography variant="h4" fontWeight={700}>
            Projects
          </Typography>
          <Typography color="text.secondary" mt={0.5}>
            Manage your projects and track their progress.
          </Typography>
        </Box>

        <Button
          variant="contained"
          startIcon={<AddIcon />}
          onClick={() => setDialogOpen(true)}
        >
          Create Project
        </Button>
      </Stack>

      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          {error}
        </Alert>
      )}

      {loading ? (
        <Box display="flex" justifyContent="center" py={8}>
          <CircularProgress />
        </Box>
      ) : projects.length === 0 ? (
        <Card variant="outlined">
          <CardContent sx={{ textAlign: "center", py: 8 }}>
            <FolderOutlinedIcon
              sx={{ fontSize: 52, color: "text.secondary", mb: 1 }}
            />
            <Typography variant="h6" fontWeight={600}>
              No projects yet
            </Typography>
            <Typography color="text.secondary" mb={3}>
              Create your first project to start managing work.
            </Typography>
            <Button
              variant="contained"
              startIcon={<AddIcon />}
              onClick={() => setDialogOpen(true)}
            >
              Create your first project
            </Button>
          </CardContent>
        </Card>
      ) : (
        <Box
          sx={{
            display: "grid",
            gridTemplateColumns: {
              xs: "1fr",
              sm: "repeat(2, 1fr)",
              lg: "repeat(3, 1fr)",
            },
            gap: 2,
          }}
        >
          {projects.map((project) => (
            <Card
              key={project.id}
              variant="outlined"
              onClick={() => navigate(`/projects/${project.id}`)}
              sx={{
                  cursor: "pointer",
                  borderRadius: 2,
                  transition: "0.2s",
                  "&:hover": {
                  borderColor: "primary.main",
                  boxShadow: 2,
                  },
              }}
            >
              <CardContent>
                <Stack direction="row" spacing={2} alignItems="center" mb={2}>
                  <Box
                    sx={{
                      width: 44,
                      height: 44,
                      borderRadius: 2,
                      bgcolor: "primary.50",
                      color: "primary.main",
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "center",
                    }}
                  >
                    <FolderOutlinedIcon />
                  </Box>

                  <Box>
                    <Typography fontWeight={700}>
                      {project.name}
                    </Typography>
                    <Typography variant="caption" color="text.secondary">
                      {project.project_key}
                    </Typography>
                  </Box>
                </Stack>

                <Typography
                  variant="body2"
                  color="text.secondary"
                  sx={{ minHeight: 42 }}
                >
                  {project.description || "No description provided."}
                </Typography>

                <Typography
                  variant="caption"
                  color="text.secondary"
                  display="block"
                  mt={2}
                >
                  Created{" "}
                  {new Date(project.created_at).toLocaleDateString()}
                </Typography>
              </CardContent>
            </Card>
          ))}
        </Box>
      )}

      <Dialog
        open={dialogOpen}
        onClose={() => {
          if (!saving) {
            setDialogOpen(false);
            resetForm();
          }
        }}
        fullWidth
        maxWidth="sm"
      >
        <DialogTitle>Create Project</DialogTitle>

        <DialogContent>
          <Stack spacing={2.5} mt={1}>
            <TextField
              label="Project Name"
              placeholder="e.g. Customer Portal"
              value={projectName}
              onChange={(event) => setProjectName(event.target.value)}
              required
              fullWidth
            />

            <TextField
              label="Project Key"
              placeholder="e.g. CP"
              value={projectKey}
              onChange={(event) =>
                setProjectKey(event.target.value.toUpperCase())
              }
              required
              fullWidth
              inputProps={{ maxLength: 20 }}
              helperText="A unique identifier used in issue keys."
            />

            <TextField
              label="Description"
              placeholder="Describe the purpose of this project"
              value={description}
              onChange={(event) => setDescription(event.target.value)}
              multiline
              rows={3}
              fullWidth
            />
          </Stack>
        </DialogContent>

        <DialogActions sx={{ p: 2 }}>
          <Button
            onClick={() => {
              setDialogOpen(false);
              resetForm();
            }}
            disabled={saving}
          >
            Cancel
          </Button>

          <Button
            variant="contained"
            onClick={handleCreateProject}
            disabled={
              saving || !projectKey.trim() || !projectName.trim()
            }
          >
            {saving ? "Creating..." : "Create Project"}
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}