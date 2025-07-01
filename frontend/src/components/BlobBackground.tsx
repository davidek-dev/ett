const BlobBackground = () => {
  return (
    <>
      <div className="absolute top-1/2 left-1/4 w-40 h-40 bg-secondary rounded-full filter blur-3xl animate-move-blob-reverse opacity-70"></div>
      <div className="absolute top-1/2 right-1/4 w-40 h-40 bg-primary/80 rounded-full filter blur-3xl animate-move-blob opacity-70"></div>
    </>
  );
};

export default BlobBackground;
