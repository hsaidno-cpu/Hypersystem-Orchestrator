import { lazy, Suspense } from "react";

type DynamicOptions = {
  loading?: React.ComponentType;
};

export default function dynamic<P extends object>(
  loader: () => Promise<{ default: React.ComponentType<P> }>,
  options: DynamicOptions = {},
) {
  const LazyComponent = lazy(loader);
  return function DynamicTestAdapter(props: P) {
    const Loading = options.loading;
    return (
      <Suspense fallback={Loading ? <Loading /> : null}>
        <LazyComponent {...props} />
      </Suspense>
    );
  };
}
