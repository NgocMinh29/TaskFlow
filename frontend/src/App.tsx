import { RouterProvider } from "react-router-dom";

import { router } from "./router/index";
import { AuthProvider } from "./hooks/useAuth";

function App(): JSX.Element {
  return (
    <AuthProvider>
      <RouterProvider router={router} />
    </AuthProvider>
  );
}

export default App;
